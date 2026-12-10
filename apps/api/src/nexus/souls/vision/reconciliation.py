from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from sqlalchemy import or_, select

from nexus.souls.vision.contracts import Source
from nexus.souls.vision.models import (
    Competition,
    CompetitionAlias,
    FixtureLineup,
    Player,
    PlayerAlias,
    ReconciliationDecision,
    Season,
    SeasonAlias,
    Source as SourceModel,
    Team,
    TeamAlias,
)


ResolutionState = Literal["resolved", "new", "ambiguous", "conflicting"]


@dataclass(frozen=True)
class Resolution:
    state: ResolutionState
    canonical_id: UUID | None
    candidate_ids: tuple[UUID, ...]
    decision_id: UUID | None = None


def _record_decision(
    session,
    *,
    entity_type: str,
    submitted_identity: str,
    source_key: str | None,
    context: dict,
    candidates: list[UUID],
    state: Literal["ambiguous", "conflicting"],
) -> UUID:
    existing = session.scalars(
        select(ReconciliationDecision).where(
            ReconciliationDecision.entity_type == entity_type,
            ReconciliationDecision.submitted_identity == submitted_identity,
            ReconciliationDecision.source_id == source_key,
            ReconciliationDecision.decision_state.in_(["pending", "ambiguous", "conflicting"]),
        )
    ).all()
    for decision in existing:
        if decision.context == context:
            decision.candidates = [
                {"entity_type": entity_type, "entity_id": str(candidate)}
                for candidate in candidates
            ]
            decision.decision_state = state
            return decision.id

    decision = ReconciliationDecision(
        id=uuid4(),
        entity_type=entity_type,
        submitted_identity=submitted_identity,
        source_id=source_key,
        context=context,
        candidates=[
            {"entity_type": entity_type, "entity_id": str(candidate)}
            for candidate in candidates
        ],
        decision_state=state,
        canonical_entity_type=entity_type,
    )
    session.add(decision)
    session.flush()
    return decision.id


def _resolve_candidates(
    session,
    *,
    entity_type: str,
    submitted_identity: str,
    source_key: str | None,
    context: dict,
    exact: object | None,
    aliases: list[object],
) -> Resolution:
    candidate_ids = {alias[0] for alias in aliases}
    exact_id = exact.id if exact is not None else None
    if exact_id is not None:
        candidate_ids.add(exact_id)
    if exact_id is not None and candidate_ids - {exact_id}:
        decision_id = _record_decision(
            session,
            entity_type=entity_type,
            submitted_identity=submitted_identity,
            source_key=source_key,
            context=context,
            candidates=sorted(candidate_ids, key=str),
            state="conflicting",
        )
        return Resolution("conflicting", None, tuple(sorted(candidate_ids, key=str)), decision_id)
    if exact_id is not None:
        return Resolution("resolved", exact_id, (exact_id,))
    if len(candidate_ids) == 1:
        canonical_id = next(iter(candidate_ids))
        return Resolution("resolved", canonical_id, (canonical_id,))
    if len(candidate_ids) > 1:
        decision_id = _record_decision(
            session,
            entity_type=entity_type,
            submitted_identity=submitted_identity,
            source_key=source_key,
            context=context,
            candidates=sorted(candidate_ids, key=str),
            state="ambiguous",
        )
        return Resolution("ambiguous", None, tuple(sorted(candidate_ids, key=str)), decision_id)
    return Resolution("new", None, ())


def resolve_competition(
    session,
    *,
    submitted_identity: str,
    source_key: str | None,
) -> Resolution:
    exact = session.scalar(
        select(Competition).where(Competition.external_id == submitted_identity)
    )
    statement = select(CompetitionAlias.competition_id).where(
        CompetitionAlias.alias == submitted_identity
    )
    if source_key is None:
        aliases = session.execute(statement).all()
    else:
        aliases = session.execute(
            statement.where(
                or_(
                    CompetitionAlias.source_id == source_key,
                    CompetitionAlias.source_id.is_(None),
                )
            )
        ).all()
    return _resolve_candidates(
        session,
        entity_type="competition",
        submitted_identity=submitted_identity,
        source_key=source_key,
        context={"source_key": source_key},
        exact=exact,
        aliases=list(aliases),
    )


def resolve_season(
    session,
    *,
    competition_id: UUID,
    submitted_identity: str,
    source_key: str | None,
) -> Resolution:
    exact = session.scalar(
        select(Season).where(
            Season.competition_id == competition_id,
            Season.external_id == submitted_identity,
        )
    )
    statement = select(SeasonAlias.season_id).join(
        Season,
        SeasonAlias.season_id == Season.id,
    ).where(
        Season.competition_id == competition_id,
        SeasonAlias.alias == submitted_identity,
    )
    if source_key is None:
        aliases = session.execute(statement).all()
    else:
        aliases = session.execute(
            statement.where(
                or_(
                    SeasonAlias.source_id == source_key,
                    SeasonAlias.source_id.is_(None),
                )
            )
        ).all()
    return _resolve_candidates(
        session,
        entity_type="season",
        submitted_identity=submitted_identity,
        source_key=source_key,
        context={"competition_id": str(competition_id), "source_key": source_key},
        exact=exact,
        aliases=list(aliases),
    )


def resolve_team(
    session,
    *,
    submitted_identity: str,
    source_key: str | None,
) -> Resolution:
    exact = session.scalar(select(Team).where(Team.external_id == submitted_identity))
    statement = select(TeamAlias.team_id).where(TeamAlias.alias == submitted_identity)
    if source_key is None:
        aliases = session.execute(statement).all()
    else:
        aliases = session.execute(
            statement.where(
                or_(
                    TeamAlias.source_id == source_key,
                    TeamAlias.source_id.is_(None),
                )
            )
        ).all()
    return _resolve_candidates(
        session,
        entity_type="team",
        submitted_identity=submitted_identity,
        source_key=source_key,
        context={"source_key": source_key},
        exact=exact,
        aliases=list(aliases),
    )


def resolve_player(
    session,
    *,
    fixture_id: UUID,
    team_id: UUID,
    submitted_identity: str,
    source_key: str | None,
    require_lineup: bool = True,
) -> Resolution:
    exact = session.scalar(select(Player).where(Player.external_id == submitted_identity))
    statement = select(PlayerAlias.player_id).where(PlayerAlias.alias == submitted_identity)
    if source_key is None:
        aliases = session.execute(statement).all()
    else:
        aliases = session.execute(
            statement.where(
                or_(
                    PlayerAlias.source_id == source_key,
                    PlayerAlias.source_id.is_(None),
                )
            )
        ).all()
    resolution = _resolve_candidates(
        session,
        entity_type="player",
        submitted_identity=submitted_identity,
        source_key=source_key,
        context={
            "fixture_id": str(fixture_id),
            "team_id": str(team_id),
            "source_key": source_key,
        },
        exact=exact,
        aliases=list(aliases),
    )
    if resolution.state != "resolved" or not require_lineup:
        return resolution
    lineup = session.scalar(
        select(FixtureLineup).where(
            FixtureLineup.fixture_id == fixture_id,
            FixtureLineup.team_id == team_id,
            FixtureLineup.player_id == resolution.canonical_id,
        )
    )
    if lineup is None:
        decision_id = _record_decision(
            session,
            entity_type="player",
            submitted_identity=submitted_identity,
            source_key=source_key,
            context={
                "fixture_id": str(fixture_id),
                "team_id": str(team_id),
                "source_key": source_key,
                "reason": "missing_fixture_lineup",
            },
            candidates=list(resolution.candidate_ids),
            state="ambiguous",
        )
        return Resolution(
            "ambiguous",
            None,
            resolution.candidate_ids,
            decision_id,
        )
    return resolution


def register_source(session, source: Source) -> SourceModel:
    existing = session.scalar(
        select(SourceModel).where(SourceModel.source_key == source.id)
    )
    values = {
        "source_type": source.source_type,
        "name": source.name,
        "url": source.url,
        "publisher": source.publisher,
        "published_at": source.published_at,
        "retrieved_at": source.retrieved_at,
        "verification_status": source.verification_status,
        "reliability_level": source.reliability_level,
    }
    if existing is not None:
        existing_values = {
            key: getattr(existing, key)
            for key in values
        }
        if existing_values != values:
            raise ValueError("source metadata conflicts with registered source")
        return existing
    model = SourceModel(id=uuid4(), source_key=source.id, **values)
    session.add(model)
    session.flush()
    return model


def _canonical_entity(session, entity_type: str, entity_id: UUID) -> object | None:
    model = {
        "competition": Competition,
        "season": Season,
        "team": Team,
        "player": Player,
    }.get(entity_type)
    if model is None:
        return None
    return session.scalar(select(model).where(model.id == entity_id))


def _alias_model(session, decision: ReconciliationDecision, entity_id: UUID) -> object:
    alias_model = {
        "competition": CompetitionAlias,
        "season": SeasonAlias,
        "team": TeamAlias,
        "player": PlayerAlias,
    }.get(decision.canonical_entity_type)
    if alias_model is None:
        raise ValueError("unsupported reconciliation entity")
    identity_field = {
        "competition": "competition_id",
        "season": "season_id",
        "team": "team_id",
        "player": "player_id",
    }[decision.canonical_entity_type]
    existing = session.scalar(
        select(alias_model).where(
            getattr(alias_model, identity_field) == entity_id,
            alias_model.alias == decision.submitted_identity,
            alias_model.source_id == decision.source_id,
        )
    )
    if existing is not None:
        return existing
    alias = alias_model(
        id=uuid4(),
        **{
            identity_field: entity_id,
            "alias": decision.submitted_identity,
            "source_id": decision.source_id,
        },
    )
    session.add(alias)
    session.flush()
    return alias


def approve_reconciliation(
    session,
    *,
    decision_id: UUID,
    canonical_entity_id: UUID,
    actor: str,
) -> ReconciliationDecision:
    decision = session.get(ReconciliationDecision, decision_id)
    if decision is None:
        raise ValueError("reconciliation decision not found")
    if decision.decision_state not in ("pending", "ambiguous", "conflicting"):
        raise ValueError("reconciliation decision is already finalized")
    if decision.canonical_entity_type is None:
        raise ValueError("canonical entity type is not set")
    if _canonical_entity(session, decision.canonical_entity_type, canonical_entity_id) is None:
        raise ValueError("canonical entity not found")
    decision.canonical_entity_id = canonical_entity_id
    decision.decision_state = "approved"
    decision.actor = actor
    decision.decided_at = datetime.now(timezone.utc)
    _alias_model(session, decision, canonical_entity_id)
    return decision


def reject_reconciliation(
    session,
    *,
    decision_id: UUID,
    actor: str,
) -> ReconciliationDecision:
    decision = session.get(ReconciliationDecision, decision_id)
    if decision is None:
        raise ValueError("reconciliation decision not found")
    if decision.decision_state not in ("pending", "ambiguous", "conflicting"):
        raise ValueError("reconciliation decision is already finalized")
    decision.decision_state = "rejected"
    decision.actor = actor
    decision.decided_at = datetime.now(timezone.utc)
    return decision
