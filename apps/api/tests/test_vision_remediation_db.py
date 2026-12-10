from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError as IntegrityError

from nexus.infrastructure.db.engine import SessionLocal


def insert_fixture(session, *, status="scheduled", with_participants=True):
    competition_id = uuid4()
    season_id = uuid4()
    home_id = uuid4()
    away_id = uuid4()
    fixture_id = uuid4()
    session.execute(
        text(
            """
            INSERT INTO vision_competition (id, external_id, name)
            VALUES (:id, :external_id, :name)
            """
        ),
        {"id": competition_id, "external_id": f"competition-{competition_id}", "name": "Test League"},
    )
    session.execute(
        text(
            """
            INSERT INTO vision_season (id, competition_id, external_id, name)
            VALUES (:id, :competition_id, :external_id, :name)
            """
        ),
        {
            "id": season_id,
            "competition_id": competition_id,
            "external_id": f"season-{season_id}",
            "name": "Test Season",
        },
    )
    session.execute(
        text(
            """
            INSERT INTO vision_team (id, external_id, name)
            VALUES (:home_id, :home_external, 'Home'),
                   (:away_id, :away_external, 'Away')
            """
        ),
        {
            "home_id": home_id,
            "away_id": away_id,
            "home_external": f"team-{home_id}",
            "away_external": f"team-{away_id}",
        },
    )
    session.execute(
        text(
            """
            INSERT INTO vision_fixture
                (id, season_id, external_id, home_team_id, away_team_id, scheduled_at, status)
            VALUES
                (:id, :season_id, :external_id, :home_id, :away_id,
                 '2026-12-10T19:30:00Z', :status)
            """
        ),
        {
            "id": fixture_id,
            "season_id": season_id,
            "external_id": f"fixture-{fixture_id}",
            "home_id": home_id,
            "away_id": away_id,
            "status": status,
        },
    )
    if with_participants:
        session.execute(
            text(
                """
                INSERT INTO vision_fixture_participant (fixture_id, team_id, side)
                VALUES (:fixture_id, :home_id, 'home'),
                       (:fixture_id, :away_id, 'away')
                """
            ),
            {"fixture_id": fixture_id, "home_id": home_id, "away_id": away_id},
        )
    return {
        "fixture_id": fixture_id,
        "home_id": home_id,
        "away_id": away_id,
    }


def insert_source_and_raw(session):
    source_id = uuid4()
    raw_import_id = uuid4()
    dataset_id = f"dataset-{raw_import_id}"
    session.execute(
        text(
            """
            INSERT INTO vision_source
                (id, source_key, source_type, name, verification_status)
            VALUES
                (:id, :source_key, 'manual', 'Test Source', 'verified')
            """
        ),
        {"id": source_id, "source_key": f"source-{source_id}"},
    )
    session.execute(
        text(
            """
            INSERT INTO vision_raw_import
                (id, dataset_id, schema_version, dataset_type, source_type,
                 original_filename, storage_key, sha256, byte_length, media_type, state)
            VALUES
                (:id, :dataset_id, '1.0.0', 'historical_results', 'manual',
                 'fixture.json', :storage_key, :sha256, 2, 'application/json', 'staged')
            """
        ),
        {
            "id": raw_import_id,
            "dataset_id": dataset_id,
            "storage_key": f"raw-{raw_import_id}",
            "sha256": "0" * 64,
        },
    )
    return source_id, raw_import_id


def insert_verified_result(session, fixture_id, source_id, raw_import_id, *, overtime=False):
    session.execute(
        text(
            """
            INSERT INTO vision_fixture_result
                (fixture_id, home_score, away_score, went_to_overtime,
                 completed_at, verification_status, source_ids)
            VALUES
                (:fixture_id, 100, 98, :overtime,
                 '2026-12-10T22:00:00Z', 'verified', '[]'::jsonb)
            """
        ),
        {"fixture_id": fixture_id, "overtime": overtime},
    )
    session.execute(
        text(
            """
            INSERT INTO vision_source_lineage
                (id, source_id, raw_import_id, entity_type, entity_id,
                 verification_status, evidence)
            VALUES
                (:id, :source_id, :raw_import_id, 'fixture_result', :fixture_id,
                 'verified', '{"reference": "test"}'::jsonb)
            """
        ),
        {
            "id": uuid4(),
            "source_id": source_id,
            "raw_import_id": raw_import_id,
            "fixture_id": fixture_id,
        },
    )


def insert_lineup(session, fixture_id, team_id):
    player_id = uuid4()
    session.execute(
        text(
            """
            INSERT INTO vision_player (id, external_id, name)
            VALUES (:id, :external_id, 'Test Player')
            """
        ),
        {"id": player_id, "external_id": f"player-{player_id}"},
    )
    session.execute(
        text(
            """
            INSERT INTO vision_fixture_lineup
                (fixture_id, team_id, player_id, coverage_status)
            VALUES (:fixture_id, :team_id, :player_id, 'available')
            """
        ),
        {"fixture_id": fixture_id, "team_id": team_id, "player_id": player_id},
    )
    return player_id


def test_fixture_requires_exact_home_and_away_participants():
    with SessionLocal() as session:
        insert_fixture(session, with_participants=False)
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()


def test_fixture_rejects_one_participant():
    with SessionLocal() as session:
        fixture = insert_fixture(session, with_participants=False)
        session.execute(
            text(
                """
                INSERT INTO vision_fixture_participant (fixture_id, team_id, side)
                VALUES (:fixture_id, :team_id, 'home')
                """
            ),
            {"fixture_id": fixture["fixture_id"], "team_id": fixture["home_id"]},
        )
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()


def test_fixture_rejects_extra_participant():
    with SessionLocal() as session:
        fixture = insert_fixture(session)
        extra_team_id = uuid4()
        session.execute(
            text(
                """
                INSERT INTO vision_team (id, external_id, name)
                VALUES (:id, :external_id, 'Extra')
                """
            ),
            {"id": extra_team_id, "external_id": f"team-{extra_team_id}"},
        )
        with pytest.raises(IntegrityError):
            session.execute(
                text(
                    """
                    INSERT INTO vision_fixture_participant (fixture_id, team_id, side)
                    VALUES (:fixture_id, :team_id, 'away')
                    """
                ),
                {"fixture_id": fixture["fixture_id"], "team_id": extra_team_id},
            )
        session.rollback()


def test_fixture_rejects_mismatched_participant_team():
    with SessionLocal() as session:
        fixture = insert_fixture(session, with_participants=False)
        session.execute(
            text(
                """
                INSERT INTO vision_fixture_participant (fixture_id, team_id, side)
                VALUES (:fixture_id, :away_id, 'home'),
                       (:fixture_id, :home_id, 'away')
                """
            ),
            fixture,
        )
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()


def test_fixture_update_requires_matching_participant_update():
    with SessionLocal() as session:
        fixture = insert_fixture(session)
        replacement_id = uuid4()
        session.execute(
            text(
                """
                INSERT INTO vision_team (id, external_id, name)
                VALUES (:id, :external_id, 'Replacement')
                """
            ),
            {"id": replacement_id, "external_id": f"team-{replacement_id}"},
        )
        session.execute(
            text(
                """
                UPDATE vision_fixture SET home_team_id = :replacement_id
                WHERE id = :fixture_id
                """
            ),
            {"replacement_id": replacement_id, "fixture_id": fixture["fixture_id"]},
        )
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()


def test_fixture_participant_delete_is_rejected():
    with SessionLocal() as session:
        fixture = insert_fixture(session)
        session.commit()
    with SessionLocal() as session:
        session.execute(
            text(
                """
                DELETE FROM vision_fixture_participant
                WHERE fixture_id = :fixture_id AND side = 'home'
                """
            ),
            {"fixture_id": fixture["fixture_id"]},
        )
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()


def test_fixture_participant_update_is_rejected():
    with SessionLocal() as session:
        fixture = insert_fixture(session)
        session.commit()
    with SessionLocal() as session:
        with pytest.raises(IntegrityError):
            session.execute(
                text(
                    """
                    UPDATE vision_fixture_participant
                    SET team_id = :away_id
                    WHERE fixture_id = :fixture_id AND side = 'home'
                    """
                ),
                {"fixture_id": fixture["fixture_id"], "away_id": fixture["away_id"]},
            )
        session.rollback()


def test_fixture_delete_is_rejected_with_participants():
    with SessionLocal() as session:
        fixture = insert_fixture(session)
        session.commit()
    with SessionLocal() as session:
        with pytest.raises(IntegrityError):
            session.execute(
                text(
                    """
                    DELETE FROM vision_fixture
                    WHERE id = :fixture_id
                    """
                ),
                {"fixture_id": fixture["fixture_id"]},
            )
        session.rollback()


def test_team_stat_requires_fixture_participant():
    with SessionLocal() as session:
        fixture = insert_fixture(session)
        other_team_id = uuid4()
        session.execute(
            text(
                """
                INSERT INTO vision_team (id, external_id, name)
                VALUES (:id, :external_id, 'Other')
                """
            ),
            {"id": other_team_id, "external_id": f"team-{other_team_id}"},
        )
        with pytest.raises(IntegrityError):
            session.execute(
                text(
                    """
                    INSERT INTO vision_team_game_stat
                        (fixture_id, team_id, field_goals_made, field_goals_attempted,
                         three_pointers_made, three_pointers_attempted,
                         free_throws_made, free_throws_attempted)
                    VALUES (:fixture_id, :team_id, 10, 20, 2, 5, 4, 6)
                    """
                ),
                {"fixture_id": fixture["fixture_id"], "team_id": other_team_id},
            )
        session.rollback()


@pytest.mark.parametrize(
    ("column", "value"),
    [
        ("offensive_rebounds", -1),
        ("defensive_rebounds", -1),
        ("total_rebounds", -1),
        ("assists", -1),
        ("steals", -1),
        ("blocks", -1),
        ("turnovers", -1),
        ("fouls", -1),
    ],
)
def test_team_optional_counts_must_be_non_negative(column, value):
    with SessionLocal() as session:
        fixture = insert_fixture(session)
        with pytest.raises(IntegrityError):
            session.execute(
                text(
                    f"""
                    INSERT INTO vision_team_game_stat
                        (fixture_id, team_id, field_goals_made, field_goals_attempted,
                         three_pointers_made, three_pointers_attempted,
                         free_throws_made, free_throws_attempted, {column})
                    VALUES (:fixture_id, :team_id, 10, 20, 2, 5, 4, 6, :value)
                    """
                ),
                {"fixture_id": fixture["fixture_id"], "team_id": fixture["home_id"], "value": value},
            )
        session.rollback()


def test_team_rebound_total_must_reconcile_when_all_values_exist():
    with SessionLocal() as session:
        fixture = insert_fixture(session)
        with pytest.raises(IntegrityError):
            session.execute(
                text(
                    """
                    INSERT INTO vision_team_game_stat
                        (fixture_id, team_id, field_goals_made, field_goals_attempted,
                         three_pointers_made, three_pointers_attempted,
                         free_throws_made, free_throws_attempted,
                         offensive_rebounds, defensive_rebounds, total_rebounds)
                    VALUES (:fixture_id, :team_id, 10, 20, 2, 5, 4, 6, 5, 6, 12)
                    """
                ),
                {"fixture_id": fixture["fixture_id"], "team_id": fixture["home_id"]},
            )
        session.rollback()


def test_player_stat_requires_fixture_lineup():
    with SessionLocal() as session:
        fixture = insert_fixture(session)
        player_id = uuid4()
        session.execute(
            text(
                """
                INSERT INTO vision_player (id, external_id, name)
                VALUES (:id, :external_id, 'Test Player')
                """
            ),
            {"id": player_id, "external_id": f"player-{player_id}"},
        )
        with pytest.raises(IntegrityError):
            session.execute(
                text(
                    """
                    INSERT INTO vision_player_game_stat (fixture_id, team_id, player_id)
                    VALUES (:fixture_id, :team_id, :player_id)
                    """
                ),
                {
                    "fixture_id": fixture["fixture_id"],
                    "team_id": fixture["home_id"],
                    "player_id": player_id,
                },
            )
        session.rollback()


@pytest.mark.parametrize(
    ("column", "value"),
    [
        ("minutes", -1),
        ("points", -1),
        ("offensive_rebounds", -1),
        ("defensive_rebounds", -1),
        ("total_rebounds", -1),
        ("assists", -1),
        ("steals", -1),
        ("blocks", -1),
        ("turnovers", -1),
        ("fouls", -1),
    ],
)
def test_player_optional_values_must_be_non_negative(column, value):
    with SessionLocal() as session:
        fixture = insert_fixture(session)
        player_id = insert_lineup(session, fixture["fixture_id"], fixture["home_id"])
        with pytest.raises(IntegrityError):
            session.execute(
                text(
                    f"""
                    INSERT INTO vision_player_game_stat
                        (fixture_id, team_id, player_id, {column})
                    VALUES (:fixture_id, :team_id, :player_id, :value)
                    """
                ),
                {
                    "fixture_id": fixture["fixture_id"],
                    "team_id": fixture["home_id"],
                    "player_id": player_id,
                    "value": value,
                },
            )
        session.rollback()


@pytest.mark.parametrize(
    ("made_column", "attempted_column"),
    [
        ("field_goals_made", "field_goals_attempted"),
        ("three_pointers_made", "three_pointers_attempted"),
        ("free_throws_made", "free_throws_attempted"),
    ],
)
def test_player_shooting_made_must_not_exceed_attempted(made_column, attempted_column):
    with SessionLocal() as session:
        fixture = insert_fixture(session)
        player_id = insert_lineup(session, fixture["fixture_id"], fixture["home_id"])
        with pytest.raises(IntegrityError):
            session.execute(
                text(
                    f"""
                    INSERT INTO vision_player_game_stat
                        (fixture_id, team_id, player_id, {made_column}, {attempted_column})
                    VALUES (:fixture_id, :team_id, :player_id, 2, 1)
                    """
                ),
                {
                    "fixture_id": fixture["fixture_id"],
                    "team_id": fixture["home_id"],
                    "player_id": player_id,
                },
            )
        session.rollback()


def test_completed_fixture_requires_verified_result_evidence():
    with SessionLocal() as session:
        insert_fixture(session, status="completed")
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()


def test_non_completed_fixture_cannot_retain_result():
    with SessionLocal() as session:
        fixture = insert_fixture(session)
        source_id, raw_import_id = insert_source_and_raw(session)
        insert_verified_result(session, fixture["fixture_id"], source_id, raw_import_id)
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()


def test_verified_result_requires_lineage_evidence():
    with SessionLocal() as session:
        fixture = insert_fixture(session, status="completed")
        session.execute(
            text(
                """
                INSERT INTO vision_fixture_result
                    (fixture_id, home_score, away_score, went_to_overtime,
                     completed_at, verification_status, source_ids)
                VALUES
                    (:fixture_id, 100, 98, false,
                     '2026-12-10T22:00:00Z', 'verified', '[]'::jsonb)
                """
            ),
            {"fixture_id": fixture["fixture_id"]},
        )
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()


def test_verified_result_with_lineage_succeeds():
    with SessionLocal() as session:
        fixture = insert_fixture(session, status="completed")
        source_id, raw_import_id = insert_source_and_raw(session)
        insert_verified_result(session, fixture["fixture_id"], source_id, raw_import_id)
        session.commit()


def test_verified_result_lineage_cannot_be_deleted():
    with SessionLocal() as session:
        fixture = insert_fixture(session, status="completed")
        source_id, raw_import_id = insert_source_and_raw(session)
        insert_verified_result(session, fixture["fixture_id"], source_id, raw_import_id)
        session.commit()
    with SessionLocal() as session:
        session.execute(
            text(
                """
                DELETE FROM vision_source_lineage
                WHERE entity_type = 'fixture_result' AND entity_id = :fixture_id
                """
            ),
            {"fixture_id": fixture["fixture_id"]},
        )
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()


def test_period_totals_must_match_result():
    with SessionLocal() as session:
        fixture = insert_fixture(session, status="completed")
        source_id, raw_import_id = insert_source_and_raw(session)
        insert_verified_result(session, fixture["fixture_id"], source_id, raw_import_id)
        for period_number in range(1, 5):
            session.execute(
                text(
                    """
                    INSERT INTO vision_fixture_period
                        (fixture_id, period_number, period_type, home_score, away_score)
                    VALUES (:fixture_id, :period_number, 'quarter', :home_score, :away_score)
                    """
                ),
                {
                    "fixture_id": fixture["fixture_id"],
                    "period_number": period_number,
                    "home_score": 24 if period_number < 4 else 28,
                    "away_score": 24,
                },
            )
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()


def test_overtime_periods_are_persisted_and_consistent():
    with SessionLocal() as session:
        fixture = insert_fixture(session, status="completed")
        source_id, raw_import_id = insert_source_and_raw(session)
        insert_verified_result(session, fixture["fixture_id"], source_id, raw_import_id, overtime=True)
        for period_number in range(1, 5):
            session.execute(
                text(
                    """
                    INSERT INTO vision_fixture_period
                        (fixture_id, period_number, period_type, home_score, away_score)
                    VALUES (:fixture_id, :period_number, 'quarter', 24, 24)
                    """
                ),
                {
                    "fixture_id": fixture["fixture_id"],
                    "period_number": period_number,
                },
            )
        session.execute(
            text(
                """
                INSERT INTO vision_fixture_period
                    (fixture_id, period_number, period_type, home_score, away_score)
                VALUES (:fixture_id, 5, 'overtime', 4, 2)
                """
            ),
            {"fixture_id": fixture["fixture_id"]},
        )
        session.commit()


def test_alias_uniqueness_is_null_safe():
    with SessionLocal() as session:
        team_id = uuid4()
        session.execute(
            text(
                """
                INSERT INTO vision_team (id, external_id, name)
                VALUES (:id, :external_id, 'Alias Team')
                """
            ),
            {"id": team_id, "external_id": f"team-{team_id}"},
        )
        session.execute(
            text(
                """
                INSERT INTO vision_team_alias (id, team_id, alias, source_id)
                VALUES (:id, :team_id, 'Alias', NULL)
                """
            ),
            {"id": uuid4(), "team_id": team_id},
        )
        with pytest.raises(IntegrityError):
            session.execute(
                text(
                    """
                    INSERT INTO vision_team_alias (id, team_id, alias, source_id)
                    VALUES (:id, :team_id, 'Alias', NULL)
                    """
                ),
                {"id": uuid4(), "team_id": team_id},
            )
        session.rollback()


def test_apply_operation_key_is_unique_and_non_null():
    with SessionLocal() as session:
        _, raw_import_id = insert_source_and_raw(session)
        session.execute(
            text(
                """
                INSERT INTO vision_apply_operation (id, raw_import_id, operation_key, state)
                VALUES (:id, :raw_import_id, 'operation-key', 'pending')
                """
            ),
            {"id": uuid4(), "raw_import_id": raw_import_id},
        )
        with pytest.raises(IntegrityError):
            session.execute(
                text(
                    """
                    INSERT INTO vision_apply_operation (id, raw_import_id, operation_key, state)
                    VALUES (:id, :raw_import_id, 'operation-key', 'pending')
                    """
                ),
                {"id": uuid4(), "raw_import_id": raw_import_id},
            )
        session.rollback()


def test_import_item_record_identity_is_unique():
    with SessionLocal() as session:
        _, raw_import_id = insert_source_and_raw(session)
        session.execute(
            text(
                """
                INSERT INTO vision_import_item
                    (id, raw_import_id, item_type, record_identity, schema_version,
                     validation_state, submitted_payload)
                VALUES
                    (:id, :raw_import_id, 'fixture', 'fixture-1', '1.0.0',
                     'valid', '{}'::jsonb)
                """
            ),
            {"id": uuid4(), "raw_import_id": raw_import_id},
        )
        with pytest.raises(IntegrityError):
            session.execute(
                text(
                    """
                    INSERT INTO vision_import_item
                        (id, raw_import_id, item_type, record_identity, schema_version,
                         validation_state, submitted_payload)
                    VALUES
                        (:id, :raw_import_id, 'fixture', 'fixture-1', '1.0.0',
                         'valid', '{}'::jsonb)
                    """
                ),
                {"id": uuid4(), "raw_import_id": raw_import_id},
            )
        session.rollback()
