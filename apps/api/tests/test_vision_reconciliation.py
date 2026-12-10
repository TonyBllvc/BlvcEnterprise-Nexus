from uuid import uuid4

import pytest

from nexus.infrastructure.db.engine import SessionLocal
from nexus.souls.vision.contracts import Source
from nexus.souls.vision.models import (
    Competition,
    Fixture,
    FixtureLineup,
    FixtureParticipant,
    Player,
    PlayerAlias,
    Season,
    Team,
    TeamAlias,
)
from nexus.souls.vision.reconciliation import (
    approve_reconciliation,
    register_source,
    resolve_player,
    resolve_team,
)


def make_source(source_id):
    return Source(
        id=source_id,
        source_type="manual",
        name=f"Source {source_id}",
        verification_status="verified",
    )


def make_fixture_context(session):
    competition = Competition(id=uuid4(), external_id=f"league-{uuid4()}", name="League")
    season = Season(
        id=uuid4(),
        competition_id=competition.id,
        external_id=f"season-{uuid4()}",
        name="Season",
    )
    home = Team(id=uuid4(), external_id=f"home-{uuid4()}", name="Home")
    away = Team(id=uuid4(), external_id=f"away-{uuid4()}", name="Away")
    session.add_all([competition, season, home, away])
    session.flush()
    fixture = Fixture(
        id=uuid4(),
        season_id=season.id,
        external_id=f"fixture-{uuid4()}",
        home_team_id=home.id,
        away_team_id=away.id,
        scheduled_at="2026-12-10T19:30:00Z",
        status="scheduled",
    )
    session.add(fixture)
    session.flush()
    session.add_all(
        [
            FixtureParticipant(fixture_id=fixture.id, team_id=home.id, side="home"),
            FixtureParticipant(fixture_id=fixture.id, team_id=away.id, side="away"),
        ]
    )
    session.flush()
    return fixture, home, away


def test_source_specific_team_alias_resolves_without_fuzzy_matching():
    with SessionLocal.begin() as session:
        register_source(session, make_source("source-a"))
        register_source(session, make_source("source-b"))
        team_a = Team(id=uuid4(), external_id=f"team-{uuid4()}", name="Team A")
        team_b = Team(id=uuid4(), external_id=f"team-{uuid4()}", name="Team B")
        alias = f"Shared Alias {uuid4()}"
        session.add_all(
            [
                team_a,
                team_b,
                TeamAlias(
                    id=uuid4(),
                    team_id=team_a.id,
                    alias=alias,
                    source_id="source-a",
                ),
                TeamAlias(
                    id=uuid4(),
                    team_id=team_b.id,
                    alias=alias,
                    source_id="source-b",
                ),
            ]
        )
        session.flush()

        resolved = resolve_team(
            session,
            submitted_identity=alias,
            source_key="source-a",
        )
        ambiguous = resolve_team(
            session,
            submitted_identity=alias,
            source_key=None,
        )

    assert resolved.state == "resolved"
    assert resolved.canonical_id == team_a.id
    assert ambiguous.state == "ambiguous"
    assert set(ambiguous.candidate_ids) == {team_a.id, team_b.id}


def test_exact_team_identity_conflicting_with_alias_is_reported():
    with SessionLocal.begin() as session:
        register_source(session, make_source("source-a"))
        exact_identity = f"exact-team-{uuid4()}"
        exact = Team(id=uuid4(), external_id=exact_identity, name="Exact")
        alias_target = Team(id=uuid4(), external_id=f"team-{uuid4()}", name="Alias")
        session.add_all(
            [
                exact,
                alias_target,
                TeamAlias(
                    id=uuid4(),
                    team_id=alias_target.id,
                    alias=exact_identity,
                    source_id="source-a",
                ),
            ]
        )
        session.flush()

        resolution = resolve_team(
            session,
            submitted_identity=exact_identity,
            source_key="source-a",
        )

    assert resolution.state == "conflicting"
    assert resolution.canonical_id is None
    assert set(resolution.candidate_ids) == {exact.id, alias_target.id}


def test_player_alias_requires_fixture_lineup():
    with SessionLocal.begin() as session:
        register_source(session, make_source("source-a"))
        fixture, home, _ = make_fixture_context(session)
        player = Player(id=uuid4(), external_id=f"player-{uuid4()}", name="Player")
        alias = f"Player Alias {uuid4()}"
        session.add(player)
        session.flush()
        session.add_all(
            [
                PlayerAlias(
                    id=uuid4(),
                    player_id=player.id,
                    alias=alias,
                    source_id="source-a",
                ),
                FixtureLineup(
                    fixture_id=fixture.id,
                    team_id=home.id,
                    player_id=player.id,
                    coverage_status="available",
                ),
            ]
        )
        session.flush()

        resolved = resolve_player(
            session,
            fixture_id=fixture.id,
            team_id=home.id,
            submitted_identity=alias,
            source_key="source-a",
        )
        missing = resolve_player(
            session,
            fixture_id=fixture.id,
            team_id=home.id,
            submitted_identity="Missing Player",
            source_key="source-a",
        )

    assert resolved.state == "resolved"
    assert resolved.canonical_id == player.id
    assert missing.state == "new"


def test_operator_approval_records_alias_and_decision():
    with SessionLocal.begin() as session:
        register_source(session, make_source("source-a"))
        team_a = Team(id=uuid4(), external_id=f"team-{uuid4()}", name="Team A")
        team_b = Team(id=uuid4(), external_id=f"team-{uuid4()}", name="Team B")
        alias = f"Ambiguous {uuid4()}"
        session.add_all(
            [
                team_a,
                team_b,
                TeamAlias(
                    id=uuid4(),
                    team_id=team_a.id,
                    alias=alias,
                    source_id="source-a",
                ),
                TeamAlias(
                    id=uuid4(),
                    team_id=team_b.id,
                    alias=alias,
                    source_id="source-a",
                ),
            ]
        )
        session.flush()
        resolution = resolve_team(
            session,
            submitted_identity=alias,
            source_key="source-a",
        )
        assert resolution.decision_id is not None
        decision = approve_reconciliation(
            session,
            decision_id=resolution.decision_id,
            canonical_entity_id=team_a.id,
            actor="test-operator",
        )
        assert decision.decision_state == "approved"
        assert decision.actor == "test-operator"
        alias_count = len(
            session.scalars(
                TeamAlias.__table__.select().where(
                    TeamAlias.alias == alias,
                    TeamAlias.team_id == team_a.id,
                )
            ).all()
        )
        assert alias_count == 1


def test_source_metadata_conflict_is_rejected():
    with SessionLocal.begin() as session:
        register_source(session, make_source("source-a"))
        with pytest.raises(ValueError, match="source metadata conflicts"):
            register_source(
                session,
                Source(
                    id="source-a",
                    source_type="manual",
                    name="Different Name",
                    verification_status="verified",
                ),
            )
