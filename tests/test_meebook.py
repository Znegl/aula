from custom_components.aula.client import meebook_weekplan_data

PERSON = {
    "id": 1,
    "name": "Luna Kjær Grinderslev",
    "weekPlan": [
        {
            "date": "mandag 7. dec.",
            "tasks": [
                {
                    "id": 10,
                    "type": "comment",
                    "author": "Zella",
                    "group": "2C",
                    "pill": "billedkunst",
                    "content": "Vi laver julesokker færdige. Vi skal se 2.As teater.",
                    "editUrl": "https://app.meebook.com/x",
                },
                {"id": 11, "type": "comment", "pill": "Dansk, Matematik", "content": "Stationer\r\nOg mere"},
            ],
        },
        {"date": "tirsdag 8. dec.", "tasks": []},
        {
            "date": "onsdag 9. dec.",
            "tasks": [{"id": 12, "type": "assignment", "pill": "Ingen fag tilknyttet", "title": "Husk bøger"}],
        },
    ],
}


def test_days_get_real_iso_dates():
    data = meebook_weekplan_data(PERSON, "2026-W50")
    assert [d["date"] for d in data] == ["2026-12-07", "2026-12-08", "2026-12-09"]
    assert [d["weekday"] for d in data] == ["mandag", "tirsdag", "onsdag"]


def test_task_fields_and_clean_text():
    task = meebook_weekplan_data(PERSON, "2026-W50")[0]["tasks"][0]
    assert task["subjects"] == ["billedkunst"]
    assert task["author"] == "Zella"
    assert task["group"] == "2C"
    assert task["url"] == "https://app.meebook.com/x"
    assert "2.As" in task["text"] and "\\" not in task["text"]


def test_multiple_subjects_and_newlines():
    task = meebook_weekplan_data(PERSON, "2026-W50")[0]["tasks"][1]
    assert task["subjects"] == ["Dansk", "Matematik"]
    assert task["text"] == "Stationer\nOg mere"
    assert task["author"] is None


def test_empty_day_and_no_subject_assignment():
    data = meebook_weekplan_data(PERSON, "2026-W50")
    assert data[1]["tasks"] == []
    assert data[2]["tasks"][0]["subjects"] == []
    assert data[2]["tasks"][0]["text"] == "Husk bøger"
    assert data[2]["tasks"][0]["type"] == "assignment"


def test_bad_input_gives_empty_list():
    assert meebook_weekplan_data(PERSON, "bad") == []
    assert meebook_weekplan_data({}, "2026-W50") == []
    assert meebook_weekplan_data({"weekPlan": [{"date": "?", "tasks": []}]}, "2026-W50") == []


def test_literal_backslash_n_becomes_newline():
    person = {"weekPlan": [{"date": "onsdag 9. dec.", "tasks": [{"id": 1, "type": "comment", "pill": "Dansk", "content": "Biblioteket. Husk bøger. \\n\\nLæs videre."}]}]}
    task = meebook_weekplan_data(person, "2026-W50")[0]["tasks"][0]
    assert task["text"] == "Biblioteket. Husk bøger. \n\nLæs videre."
