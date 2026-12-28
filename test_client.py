import pytest

from client import AsterixError, run_query


def test_count_users():
    r = run_query("SELECT VALUE COUNT(*) FROM TinySocial.FacebookUsers;")
    assert r["status"] == "success"
    assert r["rows"] == [10]


def test_args_parameter():
    r = run_query("SELECT VALUE u.name FROM TinySocial.FacebookUsers u WHERE u.id = $1;",
                  args=[1])
    assert r["rows"] == ["MargaritaStoddard"]


def test_readonly_blocks_drop():
    with pytest.raises(AsterixError) as e:
        run_query("DROP DATASET TinySocial.FacebookUsers;")
    assert "read-only mode" in e.value.msg
    # the dataset must still be there
    assert run_query("SELECT VALUE COUNT(*) FROM TinySocial.FacebookUsers;")["rows"] == [10]


# TODO (you): 7 more tests, same pattern
# 1. filter: users whose id > 5 (how many?)
# 2. UNNEST u.employment: list organization names
# 3. join FacebookUsers u and FacebookMessages m on m.`author-id` = u.id
# 4. GROUP BY author-id with COUNT(*)
# 5. ORDER BY ... LIMIT 3: check you get exactly 3 rows
# 6. Metadata: SELECT VALUE d.DatasetName FROM Metadata.`Dataset` d
#    WHERE d.DataverseName = "TinySocial" -> 4 names
# 7. max_rows: run a query returning 15 rows with max_rows=5,
#    check len(rows) == 5 and truncated is True


def test_filter_id_greater_than_5():
    r = run_query("SELECT VALUE u.id FROM TinySocial.FacebookUsers u WHERE u.id > 5;")
    assert sorted(r["rows"]) == [6, 7, 8, 9, 10]


def test_unnest_employment():
    r = run_query("SELECT VALUE e.`organization-name` "
                  "FROM TinySocial.FacebookUsers u UNNEST u.employment e;")
    assert len(r["rows"]) == 10


def test_join_users_and_messages():
    r = run_query("SELECT u.name, m.message "
                  "FROM TinySocial.FacebookUsers u, TinySocial.FacebookMessages m "
                  "WHERE m.`author-id` = u.id;")
    assert len(r["rows"]) == 15


def test_group_by_author():
    r = run_query("SELECT m.`author-id` AS author, COUNT(*) AS n "
                  "FROM TinySocial.FacebookMessages m "
                  "GROUP BY m.`author-id` ORDER BY n DESC, author;")
    assert len(r["rows"]) == 8
    assert r["rows"][0] == {"author": 1, "n": 5}


def test_order_by_limit():
    r = run_query("SELECT VALUE u.name FROM TinySocial.FacebookUsers u "
                  "ORDER BY u.id DESC LIMIT 3;")
    assert r["rows"] == ["BramHatch", "WoodrowNehling", "NilaMilliron"]


def test_metadata_lists_datasets():
    r = run_query("SELECT VALUE d.DatasetName FROM Metadata.`Dataset` d "
                  "WHERE d.DataverseName = 'TinySocial';")
    assert sorted(r["rows"]) == ["FacebookMessages", "FacebookUsers",
                                 "TweetMessages", "TwitterUsers"]


def test_max_rows_truncates():
    r = run_query("SELECT VALUE m.`message-id` FROM TinySocial.FacebookMessages m;",
                  max_rows=5)
    assert len(r["rows"]) == 5
    assert r["truncated"] is True


def test_error_code_is_parsed():
    with pytest.raises(AsterixError) as e:
        run_query("DROP DATASET TinySocial.FacebookUsers;")
    assert e.value.error_code == "ASX0044"


def test_timeout():
    with pytest.raises(AsterixError) as e:
        run_query("SELECT VALUE COUNT(*) FROM range(1, 200000000) r;", timeout="1ms")
    assert e.value.error_code == "ASX0030"
