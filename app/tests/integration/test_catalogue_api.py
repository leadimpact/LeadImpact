import httpx
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from modules.academics.models import Course, Programme, ProgrammeCourse
from seed import seed


async def test_readyz_reports_the_database(client: httpx.AsyncClient) -> None:
    r = await client.get("/readyz")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "database": "up"}


async def test_lists_every_major_at_every_level(client: httpx.AsyncClient) -> None:
    r = await client.get("/v1/public/programmes")
    assert r.status_code == 200
    programmes = r.json()
    assert len(programmes) == 50  # Theology at 6 levels + 11 majors at 4
    published = [p for p in programmes if p["curriculum_published"]]
    assert [(p["slug"], p["code"], p["college_slug"]) for p in published] == [
        ("chaplaincy-bachelor", "BCPC", "counseling"),
        ("christian-leadership-bachelor", "BCL", "leadership"),
    ]


async def test_bcpc_curriculum_by_year_and_semester(client: httpx.AsyncClient) -> None:
    r = await client.get("/v1/public/programmes/bcpc")
    assert r.status_code == 200
    body = r.json()
    assert body["award_title"] == "Bachelor of Chaplaincy and Pastoral Care"
    assert (body["course_count"], body["curriculum_credits"], body["total_credits"]) == (40, 120, 120)
    assert [y["theme"] for y in body["years"]] == [
        "Foundations",
        "Core pastoral practice",
        "Specialised chaplaincy settings",
        "Leadership, research and internship",
    ]
    for year in body["years"]:
        assert year["credits"] == 30
        assert [(s["semester"], s["credits"], len(s["courses"])) for s in year["semesters"]] == [
            (1, 15, 5),
            (2, 15, 5),
        ]
    year2_sem1 = body["years"][1]["semesters"][0]["courses"]
    assert year2_sem1[1] == {
        "code": "CHP 213",
        "title": "Pastoral Care and Counselling",
        "credits": 3,
        "is_core": True,
    }

    by_slug = await client.get("/v1/public/programmes/chaplaincy-bachelor")
    assert by_slug.json() == body


async def test_bcl_curriculum_shares_year_1_courses_with_bcpc(client: httpx.AsyncClient) -> None:
    body = (await client.get("/v1/public/programmes/bcl")).json()
    assert body["award_title"] == "Bachelor of Christian Leadership"
    assert (body["course_count"], body["curriculum_credits"], body["total_credits"]) == (39, 120, 120)
    year4 = body["years"][3]
    assert year4["theme"] == "Leadership Mastery, Legacy and Generational Influence"
    assert [(s["credits"], len(s["courses"])) for s in year4["semesters"]] == [(15, 5), (15, 4)]
    assert year4["semesters"][1]["courses"][-1]["code"] == "RES 422"
    assert year4["semesters"][1]["courses"][-1]["credits"] == 6

    shared = (await client.get("/v1/public/courses/bib-111")).json()
    assert shared["description"].startswith("The historical, theological, prophetic")
    assert [p["programme_code"] for p in shared["programmes"]] == ["BCPC", "BCL"]


async def test_programme_without_curriculum_has_no_years(client: httpx.AsyncClient) -> None:
    body = (await client.get("/v1/public/programmes/theology-doctorate")).json()
    assert (body["curriculum_published"], body["course_count"], body["years"]) == (False, 0, [])


async def test_course_detail_with_content_fields(client: httpx.AsyncClient) -> None:
    r = await client.get("/v1/public/courses/cps-421")
    assert r.status_code == 200
    body = r.json()
    assert body["title"] == "Community, Public Safety and Sports Chaplaincy"
    assert body["content_status"] == "awaiting_content"
    assert (body["description"], body["learning_outcomes"], body["units"], body["assessments"]) == (
        None,
        [],
        [],
        [],
    )
    assert body["programmes"] == [
        {
            "programme_slug": "chaplaincy-bachelor",
            "programme_code": "BCPC",
            "award_title": "Bachelor of Chaplaincy and Pastoral Care",
            "year": 4,
            "semester": 2,
        }
    ]
    assert "old_code" not in body  # internal only


async def test_unknown_programme_and_course_are_404(client: httpx.AsyncClient) -> None:
    assert (await client.get("/v1/public/programmes/nope")).status_code == 404
    assert (await client.get("/v1/public/courses/XYZ 111")).status_code == 404
    assert (await client.get("/v1/public/courses/not-a-code")).status_code == 404


async def test_reseeding_changes_nothing(session: AsyncSession) -> None:
    async def counts() -> tuple[int | None, ...]:
        models = (Programme, Course, ProgrammeCourse)
        return tuple([await session.scalar(select(func.count()).select_from(m)) for m in models])

    before = await counts()
    await seed(session)
    # 40 BCPC + 39 BCL courses, five of them shared.
    assert await counts() == before == (50, 74, 79)
