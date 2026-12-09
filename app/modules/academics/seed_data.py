"""Reference data from LIU's own sources. Nothing here is invented.

- Colleges, majors and levels: the public website (web/src/content/colleges.ts, programs.ts).
- BCPC curriculum: BCPC_Course_Curriculum.pdf (40 courses, 120 credits). The same titles are shown on
  the website (web/src/content/curricula.ts). Old codes are kept for transcripts and imports.
- Grading scale: web/src/content/academics.ts (standard 4.0 scale, still to be confirmed by the Registrar).
- Fee rules: USD 200 per course, USD 500 per complete group of 3 (web/src/content/colleges.ts TUITION).

Other majors are seeded as programmes without courses until LIU publishes their curricula.
"""

from dataclasses import dataclass
from decimal import Decimal

from modules.academics.models import Level

ALL_LEVELS = (
    Level.CERTIFICATE,
    Level.DIPLOMA,
    Level.ASSOCIATE,
    Level.BACHELOR,
    Level.MASTER,
    Level.DOCTORATE,
)
STANDARD_LEVELS = (Level.CERTIFICATE, Level.DIPLOMA, Level.BACHELOR, Level.MASTER)

# slug, full name, short name — in the order the website numbers them.
COLLEGES: list[tuple[str, str, str]] = [
    ("theology", "College of Theology & Biblical Studies", "Theology & Biblical Studies"),
    ("counseling", "College of Christian Counseling", "Christian Counseling"),
    ("education", "Joyce Wyrostek College of Christian Education", "Christian Education"),
    ("leadership", "College of Christian Leadership & Management", "Leadership & Management"),
    ("communication", "College of Communication", "Communication"),
    ("ministry", "Randolph Gurley College of Ministry", "Ministry"),
    ("multimedia", "College of Multimedia Technology", "Multimedia"),
]

# slug, name, college slug, levels offered.
MAJORS: list[tuple[str, str, str, tuple[Level, ...]]] = [
    ("theology", "Theology", "theology", ALL_LEVELS),
    ("biblical-studies", "Biblical Studies", "theology", STANDARD_LEVELS),
    ("prophetic-ministry", "Prophetic Ministry", "theology", STANDARD_LEVELS),
    ("christian-counseling", "Christian Counseling", "counseling", STANDARD_LEVELS),
    ("chaplaincy", "Chaplaincy", "counseling", STANDARD_LEVELS),
    ("christian-education", "Christian Education", "education", STANDARD_LEVELS),
    ("youth-ministry", "Youth Ministry", "education", STANDARD_LEVELS),
    ("christian-leadership", "Christian Leadership", "leadership", STANDARD_LEVELS),
    ("christian-entrepreneurship", "Christian Entrepreneurship", "leadership", STANDARD_LEVELS),
    ("ministry", "Ministry", "ministry", STANDARD_LEVELS),
    ("missions-evangelism", "Missions & Evangelism", "ministry", STANDARD_LEVELS),
    ("worship-ministry", "Worship Ministry", "ministry", STANDARD_LEVELS),
]


@dataclass(frozen=True)
class SeedCourse:
    code: str
    title: str
    credits: int
    old_code: str


@dataclass(frozen=True)
class SeedYear:
    year: int
    theme: str
    semesters: tuple[tuple[SeedCourse, ...], tuple[SeedCourse, ...]]


@dataclass(frozen=True)
class SeedCurriculum:
    major: str
    level: Level
    code: str
    award_title: str
    duration_years: int
    total_credits: int
    years: tuple[SeedYear, ...]


def _c(code: str, title: str, old_code: str, credits: int = 3) -> SeedCourse:
    return SeedCourse(code, title, credits, old_code)


BCPC = SeedCurriculum(
    major="chaplaincy",
    level=Level.BACHELOR,
    code="BCPC",
    award_title="Bachelor of Chaplaincy and Pastoral Care",
    duration_years=4,
    total_credits=120,
    years=(
        SeedYear(
            1,
            "Foundations",
            (
                (
                    _c("CHP 111", "Introduction to Chaplaincy", "CHP 101"),
                    _c("BIB 111", "Old Testament Survey", "BIB 101"),
                    _c("COM 111", "Academic Writing, Communication and Digital Literacy", "COM 101"),
                    _c("SFM 111", "Christian Spiritual Formation", "SFM 101"),
                    _c("PSY 111", "Introduction to Psychology", "PSY 101"),
                ),
                (
                    _c("BIB 122", "New Testament Survey", "BIB 102"),
                    _c("THL 121", "Christian Theology I", "THL 102"),
                    _c("CHP 122", "Communication, Attentive Listening and Group Facilitation", "CHP 102"),
                    _c("REL 121", "World Religions and African Spiritualities", "REL 102"),
                    _c("ETH 121", "Christian and Professional Ethics", "ETH 102"),
                ),
            ),
        ),
        SeedYear(
            2,
            "Core pastoral practice",
            (
                (
                    _c("THL 212", "Christian Theology II, Pneumatology and Liturgical Care", "THL 201"),
                    _c("CHP 213", "Pastoral Care and Counselling", "CHP 201"),
                    _c("HDP 211", "Human Development Across the Lifespan", "HDP 201"),
                    _c("CUL 211", "Cultural Competence, Diversity and Religious Literacy", "CUL 201"),
                    _c("CFE 211", "Supervised Chaplaincy Field Education I", "CFE 201"),
                ),
                (
                    _c("CRT 221", "Crisis Intervention and Trauma-Informed Care", "CRT 202"),
                    _c("GRF 221", "Grief, Loss, Death and Dying", "GRF 202"),
                    _c("FAM 221", "Family Systems, Marriage and Relationship Care", "FAM 202"),
                    _c("LAW 221", "Chaplaincy Law, Ethics and Safeguarding", "LAW 202"),
                    _c("CFE 222", "Supervised Chaplaincy Field Education II", "CFE 202"),
                ),
            ),
        ),
        SeedYear(
            3,
            "Specialised chaplaincy settings",
            (
                (
                    _c("HCC 311", "Healthcare and Hospital Chaplaincy", "HCC 301"),
                    _c("BIO 311", "Healthcare Ethics, Hospice and Palliative Care", "BIO 301"),
                    _c("MHA 311", "Mental Health, Addiction and Suicide Prevention", "MHA 301"),
                    _c("SAD 311", "Spiritual Assessment, Care Planning and Documentation", "SAD 301"),
                    _c("CFE 313", "Supervised Clinical Formation III", "CFE 301"),
                ),
                (
                    _c("COR 321", "Prison and Correctional Chaplaincy", "COR 302"),
                    _c("MIL 321", "Military, Police and Security Chaplaincy", "MIL 302"),
                    _c("EDU 321", "School, University and Youth Chaplaincy", "EDU 302"),
                    _c("DIS 321", "Disaster, Humanitarian and Emergency Chaplaincy", "DIS 302"),
                    _c("CFE 324", "Supervised Clinical Formation IV", "CFE 302"),
                ),
            ),
        ),
        SeedYear(
            4,
            "Leadership, research and internship",
            (
                (
                    _c("WPC 411", "Workplace, Corporate and Marketplace Chaplaincy", "WPC 401"),
                    _c("PCB 411", "Conflict Transformation, Peacebuilding and Reconciliation", "PCB 401"),
                    _c("LAD 411", "Chaplaincy Leadership, Administration and Quality Improvement", "LAD 401"),
                    _c("RES 411", "Research Methods in Chaplaincy and Spiritual Care", "RES 401"),
                    _c("INT 411", "Senior Chaplaincy Internship I", "INT 401"),
                ),
                (
                    # Was COM 402: renumbered so it no longer shares the COM prefix with COM 111.
                    _c("CPS 421", "Community, Public Safety and Sports Chaplaincy", "COM 402"),
                    _c("SUP 421", "Clinical Supervision, Self-Care and Continuing Formation", "SUP 402"),
                    _c("POL 421", "Public Policy, Advocacy and Chaplaincy Regulation", "POL 402"),
                    _c("CAP 421", "Chaplaincy Research Project and Competency Portfolio", "CAP 402"),
                    _c("INT 422", "Senior Chaplaincy Internship II", "INT 402"),
                ),
            ),
        ),
    ),
)

CURRICULA = [BCPC]

# letter, min, max, points, meaning, passes, transferable
GRADE_SCALE: list[tuple[str, Decimal, Decimal, Decimal, str, bool, bool]] = [
    ("A", Decimal(90), Decimal(100), Decimal("4.00"), "Excellent", True, True),
    ("B", Decimal(80), Decimal("89.99"), Decimal("3.00"), "Good", True, True),
    ("C", Decimal(70), Decimal("79.99"), Decimal("2.00"), "Satisfactory", True, True),
    ("D", Decimal(60), Decimal("69.99"), Decimal("1.00"), "Pass", True, False),
    ("F", Decimal(0), Decimal("59.99"), Decimal("0.00"), "Fail", False, False),
]
