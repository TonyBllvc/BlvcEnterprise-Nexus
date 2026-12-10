from datetime import datetime, timezone
from hashlib import sha256
from uuid import NAMESPACE_URL, UUID, uuid4, uuid5

from sqlalchemy import func, select, text

from nexus.infrastructure.db.engine import SessionLocal
from nexus.souls.vision.models import (
    ApplyAudit,
    ApplyOperation,
    CanonicalRevision,
    Competition,
    Fixture,
    FixtureLineup,
    FixtureParticipant,
    FixturePeriod,
    FixtureResult,
    ImportItem,
    Player,
    PlayerGameStat,
    RawImport,
    Season,
    SourceLineage,
    Team,
    TeamGameStat,
)
from nexus.souls.vision.reconciliation import (
    register_source,
    resolve_competition,
    resolve_player,
    resolve_season,
    resolve_team,
)
from nexus.souls.vision.service import parse_dataset_with_items
from nexus.souls.vision.storage import RawImportStorage


class ApplyError(Exception):
    pass


class ApplyNotFound(ApplyError):
    pass


class ApplyConflict(ApplyError):
    pass


class ApplyValidationError(ApplyError):
    pass


class ApplyFailed(ApplyError):
    pass


class ApplyRecoveryRequired(ApplyError):
    pass


def _fingerprint(dataset_id: str, raw: RawImport, operation_key: str) -> str:
    value = f"{dataset_id}:{operation_key}:{raw.sha256}:{raw.byte_length}"
    return sha256(value.encode()).hexdigest()


def _revision(
    session,
    *,
    entity_type: str,
    entity_id: UUID,
    after: dict,
    actor: str,
    raw_import_id: UUID,
    import_item_id: UUID | None,
) -> CanonicalRevision:
    revision_number = session.scalar(
        select(func.max(CanonicalRevision.revision_number)).where(
            CanonicalRevision.entity_type == entity_type,
            CanonicalRevision.entity_id == entity_id,
        )
    ) or 0
    revision = CanonicalRevision(
        id=uuid4(),
        entity_type=entity_type,
        entity_id=entity_id,
        revision_number=revision_number + 1,
        change_type="create",
        before=None,
        after=after,
        raw_import_id=raw_import_id,
        import_item_id=import_item_id,
        actor=actor,
    )
    session.add(revision)
    return revision


def _lineage(
    session,
    *,
    source,
    raw_import_id: UUID,
    import_item_id: UUID | None,
    entity_type: str,
    entity_id: UUID,
    verification_status: str,
) -> SourceLineage:
    existing = session.scalar(
        select(SourceLineage).where(
            SourceLineage.source_id == source.id,
            SourceLineage.raw_import_id == raw_import_id,
            SourceLineage.entity_type == entity_type,
            SourceLineage.entity_id == entity_id,
        )
    )
    if existing is not None:
        return existing
    lineage = SourceLineage(
        id=uuid4(),
        source_id=source.id,
        raw_import_id=raw_import_id,
        import_item_id=import_item_id,
        entity_type=entity_type,
        entity_id=entity_id,
        source_record_id=None,
        verification_status=verification_status,
        evidence={"raw_import_id": str(raw_import_id)},
    )
    session.add(lineage)
    return lineage


def _source_map(session, dataset) -> dict[str, object]:
    result = {}
    for source in dataset.sources:
        result[source.id] = register_source(session, source)
    return result


def _source_ids(
    dataset,
    fixture,
    *,
    source_map: dict[str, object],
    require_verified=False,
) -> list[object]:
    source_ids = fixture.source_ids
    if require_verified and not source_ids:
        raise ApplyValidationError("verified fixture result requires source evidence")
    try:
        return [source_map[source_id] for source_id in source_ids]
    except KeyError as error:
        raise ApplyValidationError("fixture source reference is not registered") from error


def _canonical_entity(
    session,
    *,
    entity_type: str,
    submitted_identity: str,
    source_key: str | None,
    competition_id: UUID | None = None,
) -> tuple[object, bool]:
    if entity_type == "competition":
        resolution = resolve_competition(
            session,
            submitted_identity=submitted_identity,
            source_key=source_key,
        )
        model = Competition
        fields = {"external_id": submitted_identity, "name": submitted_identity}
    elif entity_type == "season":
        if competition_id is None:
            raise ApplyValidationError("season resolution requires competition")
        resolution = resolve_season(
            session,
            competition_id=competition_id,
            submitted_identity=submitted_identity,
            source_key=source_key,
        )
        model = Season
        fields = {
            "competition_id": competition_id,
            "external_id": submitted_identity,
            "name": submitted_identity,
        }
    elif entity_type == "team":
        resolution = resolve_team(
            session,
            submitted_identity=submitted_identity,
            source_key=source_key,
        )
        model = Team
        fields = {"external_id": submitted_identity, "name": submitted_identity}
    else:
        raise ApplyValidationError(f"unsupported canonical entity {entity_type}")

    if resolution.state in ("ambiguous", "conflicting"):
        raise ApplyValidationError(
            f"{entity_type} identity requires operator reconciliation"
        )
    if resolution.state == "resolved":
        entity = session.get(model, resolution.canonical_id)
        if entity is None:
            raise ApplyValidationError(f"{entity_type} canonical entity is unavailable")
        return entity, False
    entity = model(id=uuid4(), **fields)
    session.add(entity)
    session.flush()
    return entity, True


def _fixture(
    session,
    *,
    dataset,
    fixture,
    season,
    home,
    away,
    actor: str,
    raw_import_id: UUID,
    item: ImportItem,
    sources: list[object],
) -> Fixture:
    existing = session.scalar(
        select(Fixture).where(
            Fixture.season_id == season.id,
            Fixture.external_id == fixture.id,
        )
    )
    if existing is None:
        entity = Fixture(
            id=uuid4(),
            season_id=season.id,
            external_id=fixture.id,
            home_team_id=home.id,
            away_team_id=away.id,
            scheduled_at=fixture.scheduled_at,
            status=fixture.status,
        )
        session.add(entity)
        session.flush()
        _revision(
            session,
            entity_type="fixture",
            entity_id=entity.id,
            after={
                "season_id": str(season.id),
                "external_id": fixture.id,
                "home_team_id": str(home.id),
                "away_team_id": str(away.id),
                "status": fixture.status,
            },
            actor=actor,
            raw_import_id=raw_import_id,
            import_item_id=item.id,
        )
    else:
        if (
            existing.home_team_id != home.id
            or existing.away_team_id != away.id
            or existing.status != fixture.status
            or existing.scheduled_at != fixture.scheduled_at
        ):
            raise ApplyConflict("fixture identity conflicts with canonical data")
        entity = existing

    participants = session.scalars(
        select(FixtureParticipant).where(FixtureParticipant.fixture_id == entity.id)
    ).all()
    participant_map = {participant.side: participant.team_id for participant in participants}
    expected = {"home": home.id, "away": away.id}
    if participants:
        if participant_map != expected or len(participants) != 2:
            raise ApplyConflict("fixture participants conflict with canonical data")
    else:
        session.add_all(
            [
                FixtureParticipant(fixture_id=entity.id, team_id=home.id, side="home"),
                FixtureParticipant(fixture_id=entity.id, team_id=away.id, side="away"),
            ]
        )
        session.flush()

    for source in sources:
        _lineage(
            session,
            source=source,
            raw_import_id=raw_import_id,
            import_item_id=item.id,
            entity_type="fixture",
            entity_id=entity.id,
            verification_status=source.verification_status,
        )
    return entity


def _result(
    session,
    *,
    fixture,
    canonical_fixture,
    sources,
    actor: str,
    raw_import_id: UUID,
    item: ImportItem,
) -> None:
    result = fixture.actual_result
    if result is None:
        return
    if result.verification_status == "verified" and not sources:
        raise ApplyValidationError("verified fixture result requires source evidence")
    existing = session.get(FixtureResult, canonical_fixture.id)
    if existing is None:
        existing = FixtureResult(
            fixture_id=canonical_fixture.id,
            home_score=result.home_score,
            away_score=result.away_score,
            went_to_overtime=result.went_to_overtime,
            completed_at=result.completed_at,
            verification_status=result.verification_status,
            source_ids=fixture.source_ids,
        )
        session.add(existing)
        session.flush()
        _revision(
            session,
            entity_type="fixture_result",
            entity_id=canonical_fixture.id,
            after={
                "home_score": result.home_score,
                "away_score": result.away_score,
                "went_to_overtime": result.went_to_overtime,
                "verification_status": result.verification_status,
            },
            actor=actor,
            raw_import_id=raw_import_id,
            import_item_id=item.id,
        )
    elif (
        existing.home_score != result.home_score
        or existing.away_score != result.away_score
        or existing.went_to_overtime != result.went_to_overtime
        or existing.completed_at != result.completed_at
        or existing.verification_status != result.verification_status
    ):
        raise ApplyConflict("fixture result conflicts with canonical data")

    for source in sources:
        _lineage(
            session,
            source=source,
            raw_import_id=raw_import_id,
            import_item_id=item.id,
            entity_type="fixture_result",
            entity_id=canonical_fixture.id,
            verification_status=result.verification_status,
        )

    if result.period_scores is None:
        return
    home_periods = result.period_scores["home"]
    away_periods = result.period_scores["away"]
    for index, (home_score, away_score) in enumerate(zip(home_periods, away_periods), start=1):
        period_type = "overtime" if index > 4 else "quarter"
        period_id = uuid5(NAMESPACE_URL, f"fixture-period:{canonical_fixture.id}:{index}")
        existing_period = session.scalar(
            select(FixturePeriod).where(
                FixturePeriod.fixture_id == canonical_fixture.id,
                FixturePeriod.period_number == index,
            )
        )
        if existing_period is None:
            session.add(
                FixturePeriod(
                    fixture_id=canonical_fixture.id,
                    period_number=index,
                    period_type=period_type,
                    home_score=home_score,
                    away_score=away_score,
                    source_id=sources[0].id if sources else None,
                )
            )
            session.flush()
            _revision(
                session,
                entity_type="fixture_period",
                entity_id=period_id,
                after={
                    "fixture_id": str(canonical_fixture.id),
                    "period_number": index,
                    "period_type": period_type,
                    "home_score": home_score,
                    "away_score": away_score,
                },
                actor=actor,
                raw_import_id=raw_import_id,
                import_item_id=item.id,
            )
        elif (
            existing_period.period_type != period_type
            or existing_period.home_score != home_score
            or existing_period.away_score != away_score
        ):
            raise ApplyConflict("fixture period conflicts with canonical data")
        if sources:
            _lineage(
                session,
                source=sources[0],
                raw_import_id=raw_import_id,
                import_item_id=item.id,
                entity_type="fixture_period",
                entity_id=period_id,
                verification_status=result.verification_status,
            )


def _team_statistics(
    session,
    *,
    fixture,
    canonical_fixture,
    teams: dict[str, Team],
    sources,
    actor: str,
    raw_import_id: UUID,
    item: ImportItem,
) -> None:
    if fixture.team_statistics is None:
        return
    fields = (
        "field_goals_made",
        "field_goals_attempted",
        "three_pointers_made",
        "three_pointers_attempted",
        "free_throws_made",
        "free_throws_attempted",
        "offensive_rebounds",
        "defensive_rebounds",
        "total_rebounds",
        "assists",
        "steals",
        "blocks",
        "turnovers",
        "fouls",
    )
    for side, team in teams.items():
        statistics = fixture.team_statistics.get(side)
        if statistics is None:
            continue
        values = {field: getattr(statistics, field) for field in fields}
        existing = session.scalar(
            select(TeamGameStat).where(
                TeamGameStat.fixture_id == canonical_fixture.id,
                TeamGameStat.team_id == team.id,
            )
        )
        if existing is None:
            existing = TeamGameStat(
                fixture_id=canonical_fixture.id,
                team_id=team.id,
                source_id=sources[0].id if sources else None,
                coverage_status="available",
                **values,
            )
            session.add(existing)
            session.flush()
            _revision(
                session,
                entity_type="team_game_stat",
                entity_id=uuid5(NAMESPACE_URL, f"team-stat:{canonical_fixture.id}:{team.id}"),
                after={"fixture_id": str(canonical_fixture.id), "team_id": str(team.id), **values},
                actor=actor,
                raw_import_id=raw_import_id,
                import_item_id=item.id,
            )
        elif any(getattr(existing, field) != value for field, value in values.items()):
            raise ApplyConflict("team statistics conflict with canonical data")
        if sources:
            _lineage(
                session,
                source=sources[0],
                raw_import_id=raw_import_id,
                import_item_id=item.id,
                entity_type="team_game_stat",
                entity_id=uuid5(NAMESPACE_URL, f"team-stat:{canonical_fixture.id}:{team.id}"),
                verification_status="unverified",
            )


def _player_statistics(
    session,
    *,
    fixture,
    canonical_fixture,
    teams: dict[str, Team],
    source_key: str | None,
    sources,
    actor: str,
    raw_import_id: UUID,
    item: ImportItem,
) -> None:
    if fixture.player_statistics is None:
        return
    fields = (
        "minutes",
        "points",
        "field_goals_made",
        "field_goals_attempted",
        "three_pointers_made",
        "three_pointers_attempted",
        "free_throws_made",
        "free_throws_attempted",
        "offensive_rebounds",
        "defensive_rebounds",
        "total_rebounds",
        "assists",
        "steals",
        "blocks",
        "turnovers",
        "fouls",
    )
    for statistics in fixture.player_statistics:
        team = next(
            (team for team in teams.values() if team.external_id == statistics.team_id),
            None,
        )
        if team is None:
            raise ApplyValidationError("player statistics team is not a fixture participant")
        resolution = resolve_player(
            session,
            fixture_id=canonical_fixture.id,
            team_id=team.id,
            submitted_identity=statistics.player_id,
            source_key=source_key,
            require_lineup=False,
        )
        if resolution.state in ("ambiguous", "conflicting"):
            raise ApplyValidationError("player identity requires operator reconciliation")
        if resolution.state == "resolved":
            player = session.get(Player, resolution.canonical_id)
        else:
            player = Player(
                id=uuid4(),
                external_id=statistics.player_id,
                name=statistics.player_id,
            )
            session.add(player)
            session.flush()
            _revision(
                session,
                entity_type="player",
                entity_id=player.id,
                after={"external_id": statistics.player_id, "name": statistics.player_id},
                actor=actor,
                raw_import_id=raw_import_id,
                import_item_id=item.id,
            )

        lineup = session.scalar(
            select(FixtureLineup).where(
                FixtureLineup.fixture_id == canonical_fixture.id,
                FixtureLineup.team_id == team.id,
                FixtureLineup.player_id == player.id,
            )
        )
        if lineup is None:
            session.add(
                FixtureLineup(
                    fixture_id=canonical_fixture.id,
                    team_id=team.id,
                    player_id=player.id,
                    source_id=sources[0].id if sources else None,
                    coverage_status="available",
                )
            )
            session.flush()
        elif lineup.coverage_status != "available":
            raise ApplyConflict("player lineup evidence is not available")

        values = {field: getattr(statistics, field) for field in fields}
        existing = session.scalar(
            select(PlayerGameStat).where(
                PlayerGameStat.fixture_id == canonical_fixture.id,
                PlayerGameStat.team_id == team.id,
                PlayerGameStat.player_id == player.id,
            )
        )
        if existing is None:
            session.add(
                PlayerGameStat(
                    fixture_id=canonical_fixture.id,
                    team_id=team.id,
                    player_id=player.id,
                    source_id=sources[0].id if sources else None,
                    coverage_status="available",
                    **values,
                )
            )
            session.flush()
        elif any(getattr(existing, field) != value for field, value in values.items()):
            raise ApplyConflict("player statistics conflict with canonical data")
        entity_id = uuid5(
            NAMESPACE_URL,
            f"player-stat:{canonical_fixture.id}:{team.id}:{player.id}",
        )
        if sources:
            _lineage(
                session,
                source=sources[0],
                raw_import_id=raw_import_id,
                import_item_id=item.id,
                entity_type="player_game_stat",
                entity_id=entity_id,
                verification_status="unverified",
            )


def _apply_canonical(
    session,
    *,
    raw: RawImport,
    dataset,
    parsed,
    actor: str,
    operation_key: str,
) -> dict:
    if raw.state != "staged":
        raise ApplyValidationError("raw import is not in staged state")
    if parsed.quarantine or dataset is None:
        raise ApplyValidationError("quarantined records cannot be applied")
    if not dataset.fixtures:
        raise ApplyValidationError("dataset contains no staged fixtures")

    items = session.scalars(
        select(ImportItem).where(ImportItem.raw_import_id == raw.id)
    ).all()
    item_by_identity = {item.record_identity: item for item in items}
    if len(item_by_identity) != len(items) or set(item_by_identity) != {
        fixture.id for fixture in dataset.fixtures
    }:
        raise ApplyValidationError("staged item set does not match dataset")
    if any(item.validation_state != "staged" for item in items):
        raise ApplyValidationError("staged item is not ready for apply")

    source_map = _source_map(session, dataset)
    source_key = dataset.sources[0].id if len(dataset.sources) == 1 else None
    competition, competition_created = _canonical_entity(
        session,
        entity_type="competition",
        submitted_identity=dataset.league_id,
        source_key=source_key,
    )
    if competition_created:
        _revision(
            session,
            entity_type="competition",
            entity_id=competition.id,
            after={"external_id": dataset.league_id, "name": dataset.league_id},
            actor=actor,
            raw_import_id=raw.id,
            import_item_id=None,
        )
    season, season_created = _canonical_entity(
        session,
        entity_type="season",
        submitted_identity=dataset.season_id,
        source_key=source_key,
        competition_id=competition.id,
    )
    if season_created:
        _revision(
            session,
            entity_type="season",
            entity_id=season.id,
            after={
                "competition_id": str(competition.id),
                "external_id": dataset.season_id,
                "name": dataset.season_id,
            },
            actor=actor,
            raw_import_id=raw.id,
            import_item_id=None,
        )

    fixture_ids = []
    for fixture in dataset.fixtures:
        item = item_by_identity[fixture.id]
        if item.candidate_payload != fixture.model_dump(mode="json"):
            raise ApplyValidationError("staged fixture candidate is stale")
        sources = _source_ids(
            dataset,
            fixture,
            source_map=source_map,
            require_verified=(
                fixture.actual_result is not None
                and fixture.actual_result.verification_status == "verified"
            ),
        )
        home, home_created = _canonical_entity(
            session,
            entity_type="team",
            submitted_identity=fixture.home_team_id,
            source_key=source_key,
        )
        away, away_created = _canonical_entity(
            session,
            entity_type="team",
            submitted_identity=fixture.away_team_id,
            source_key=source_key,
        )
        if home_created:
            _revision(
                session,
                entity_type="team",
                entity_id=home.id,
                after={"external_id": fixture.home_team_id, "name": fixture.home_team_id},
                actor=actor,
                raw_import_id=raw.id,
                import_item_id=item.id,
            )
        if away_created:
            _revision(
                session,
                entity_type="team",
                entity_id=away.id,
                after={"external_id": fixture.away_team_id, "name": fixture.away_team_id},
                actor=actor,
                raw_import_id=raw.id,
                import_item_id=item.id,
            )
        canonical_fixture = _fixture(
            session,
            dataset=dataset,
            fixture=fixture,
            season=season,
            home=home,
            away=away,
            actor=actor,
            raw_import_id=raw.id,
            item=item,
            sources=sources,
        )
        _result(
            session,
            fixture=fixture,
            canonical_fixture=canonical_fixture,
            sources=sources,
            actor=actor,
            raw_import_id=raw.id,
            item=item,
        )
        teams = {"home": home, "away": away}
        _team_statistics(
            session,
            fixture=fixture,
            canonical_fixture=canonical_fixture,
            teams=teams,
            sources=sources,
            actor=actor,
            raw_import_id=raw.id,
            item=item,
        )
        _player_statistics(
            session,
            fixture=fixture,
            canonical_fixture=canonical_fixture,
            teams=teams,
            source_key=source_key,
            sources=sources,
            actor=actor,
            raw_import_id=raw.id,
            item=item,
        )
        item.validation_state = "applied"
        item.checkpoint = "applied"
        fixture_ids.append(str(canonical_fixture.id))

    raw.state = "applied"
    raw.quality_report = parsed.quality.model_dump()
    session.add(
        ApplyAudit(
            id=uuid4(),
            dataset_id=dataset.dataset_id,
            action="canonical_apply",
            actor=actor,
            idempotency_key=operation_key,
        )
    )
    return {
        "dataset_id": dataset.dataset_id,
        "state": "applied",
        "fixture_ids": fixture_ids,
        "applied_records": len(dataset.fixtures),
    }


def _record_failure(
    *,
    operation_key: str,
    fingerprint: str,
    raw_id: UUID,
    raw_storage_key: str,
    raw_sha256: str,
    raw_byte_length: int,
    error: Exception,
) -> None:
    with SessionLocal.begin() as session:
        operation = session.scalar(
            select(ApplyOperation).where(ApplyOperation.operation_key == operation_key)
        )
        if operation is None:
            operation = ApplyOperation(
                id=uuid4(),
                raw_import_id=raw_id,
                operation_key=operation_key,
                request_fingerprint=fingerprint,
                state="failed",
                attempt_count=1,
            )
            session.add(operation)
        else:
            operation.state = "failed"
            operation.completed_at = datetime.now(timezone.utc)
            operation.updated_at = datetime.now(timezone.utc)
        operation.error_code = type(error).__name__
        operation.error_message = str(error)
        operation.recovery = {
            "raw_storage_key": raw_storage_key,
            "raw_sha256": raw_sha256,
            "raw_byte_length": raw_byte_length,
            "operation_key": operation_key,
            "recorded_at": datetime.now(timezone.utc).isoformat(),
        }


def apply_dataset(
    *,
    dataset_id: str,
    operation_key: str,
    actor: str,
    raw_import_dir: str,
) -> dict:
    raw_id = None
    raw_storage_key = None
    raw_sha256 = None
    raw_byte_length = None
    fingerprint = None
    try:
        with SessionLocal.begin() as session:
            session.execute(
                text("SELECT pg_advisory_xact_lock(hashtext(:operation_key))"),
                {"operation_key": operation_key},
            )
            raw = session.scalar(
                select(RawImport).where(RawImport.dataset_id == dataset_id).with_for_update()
            )
            if raw is None:
                raise ApplyNotFound("dataset not found")
            raw_id = raw.id
            raw_storage_key = raw.storage_key
            raw_sha256 = raw.sha256
            raw_byte_length = raw.byte_length
            fingerprint = _fingerprint(dataset_id, raw, operation_key)
            operation = session.scalar(
                select(ApplyOperation).where(
                    ApplyOperation.operation_key == operation_key
                ).with_for_update()
            )
            is_new_operation = operation is None
            if operation is not None:
                if operation.request_fingerprint != fingerprint:
                    raise ApplyConflict("operation key conflicts with another request")
                if operation.state == "succeeded":
                    return operation.result or {
                        "dataset_id": dataset_id,
                        "state": "applied",
                    }
            else:
                if raw.state == "applied":
                    raise ApplyConflict("dataset already applied under another operation")
                operation = ApplyOperation(
                    id=uuid4(),
                    raw_import_id=raw.id,
                    operation_key=operation_key,
                    request_fingerprint=fingerprint,
                    state="running",
                    attempt_count=1,
                    started_at=datetime.now(timezone.utc),
                )
                session.add(operation)
                session.flush()
                operation.attempt_count = 1
            operation.state = "running"
            if not is_new_operation:
                operation.attempt_count += 1
            operation.started_at = datetime.now(timezone.utc)
            operation.completed_at = None
            operation.error_code = None
            operation.error_message = None
            operation.result = None

            storage = RawImportStorage(raw_import_dir)
            storage.verify(raw.storage_key, raw.sha256, raw.byte_length)
            content = storage.read(raw.storage_key)
            parsed = parse_dataset_with_items(content, raw.original_filename)
            result = _apply_canonical(
                session,
                raw=raw,
                dataset=parsed.dataset,
                parsed=parsed,
                actor=actor,
                operation_key=operation_key,
            )
            operation.state = "succeeded"
            operation.result = result
            operation.completed_at = datetime.now(timezone.utc)
            operation.updated_at = datetime.now(timezone.utc)
            return result
    except (ApplyNotFound, ApplyConflict):
        raise
    except Exception as error:
        if (
            raw_id is None
            or raw_storage_key is None
            or raw_sha256 is None
            or raw_byte_length is None
            or fingerprint is None
        ):
            raise ApplyFailed(str(error)) from error
        try:
            _record_failure(
                operation_key=operation_key,
                fingerprint=fingerprint,
                raw_id=raw_id,
                raw_storage_key=raw_storage_key,
                raw_sha256=raw_sha256,
                raw_byte_length=raw_byte_length,
                error=error,
            )
        except Exception as failure_error:
            raise ApplyRecoveryRequired(
                "apply rolled back but failure state could not be persisted"
            ) from failure_error
        raise ApplyFailed(str(error)) from error
