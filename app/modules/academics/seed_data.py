"""Reference data from LIU's own sources. Nothing here is invented.

- Colleges, majors and levels: the public website (web/src/content/colleges.ts, programs.ts).
- BCPC curriculum: BCPC_Course_Curriculum.pdf (40 courses, 120 credits). The same titles are shown on
  the website (web/src/content/curricula.ts). Old codes are kept for transcripts and imports.
- BCL curriculum: BCL_Programme_Curriculum.pdf (39 courses, 120 credits, with a one-paragraph
  description per course). Five Year 1 courses are shared with BCPC: same code, same course row.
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
    # None for a course shared with an earlier curriculum: the first one's old code stands.
    old_code: str | None
    description: str | None = None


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


def _d(code: str, title: str, old_code: str | None, description: str, credits: int = 3) -> SeedCourse:
    return SeedCourse(code, title, credits, old_code, description)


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

# Year 1 courses shared with BCPC keep BCPC's code and title (old_code None: BCPC's stands).
# The BCL draft codes were BTH 101, SFD 101, COM 101, PSY 101 and BTH 102.
BCL = SeedCurriculum(
    major="christian-leadership",
    level=Level.BACHELOR,
    code="BCL",
    award_title="Bachelor of Christian Leadership",
    duration_years=4,
    total_credits=120,
    years=(
        SeedYear(
            1,
            "Formation of the Leader",
            (
                (
                    _d(
                        "CHL 111",
                        "Introduction to Christian Leadership",
                        "CHL 101",
                        "The meaning, nature and responsibilities of Christian leadership: leadership "
                        "styles, character, servant leadership, vision, communication, teamwork, ethics, "
                        "mentoring and "
                        "today’s leadership challenges.",
                    ),
                    _d(
                        "BIB 111",
                        "Old Testament Survey",
                        None,
                        "The historical, theological, prophetic and literary foundations of the Old "
                        "Testament, with attention to covenant, leadership, nation-building, governance and "
                        "spiritual "
                        "responsibility.",
                    ),
                    _d(
                        "SFM 111",
                        "Christian Spiritual Formation",
                        None,
                        "Prayer, fasting, meditation, worship, Bible study, discernment and Christ-like "
                        "character: the inner life that sustains leadership and service.",
                    ),
                    _d(
                        "COM 111",
                        "Academic Writing, Communication and Digital Literacy",
                        None,
                        "Academic literacy, critical reading, essay writing, referencing, public speaking, "
                        "presentation skills, digital literacy and responsible communication.",
                    ),
                    _d(
                        "PSY 111",
                        "Introduction to Psychology",
                        None,
                        "Personality, motivation, perception, cognition, learning, emotions and social "
                        "behaviour, and the psychological factors that shape leadership and relationships.",
                    ),
                ),
                (
                    _d(
                        "CHL 122",
                        "Biblical Foundations of Leadership",
                        "CHL 102",
                        "Leadership from Genesis to Revelation, through Abraham, Joseph, Moses, Joshua, "
                        "Deborah, David, Nehemiah, Daniel, Jesus Christ and the apostles.",
                    ),
                    _d(
                        "CHL 123",
                        "The Jesus Model of Leadership",
                        "CHL 103",
                        "Jesus Christ as a transformational, revolutionary, visionary, servant, strategic "
                        "and culture-changing leader, traced through the four Gospels and the opening "
                        "chapters of Acts, including His leadership under hostile conditions. Principal "
                        "text: The Jesus "
                        "Model of Leadership.",
                    ),
                    _d(
                        "CHL 124",
                        "Personal Leadership, Identity and Character Development",
                        "CHL 104",
                        "Self-leadership: personal identity, discipline, emotional maturity, integrity, "
                        "resilience, responsibility, time management and leadership habits.",
                    ),
                    _d(
                        "CHL 125",
                        "Leadership Philosophy, Ethics and Christian Worldview",
                        "CHL 105",
                        "Philosophical foundations, moral reasoning, Christian ethics, worldview formation, "
                        "competing ideologies, and how beliefs shape leadership behaviour.",
                    ),
                    _d(
                        "BIB 122",
                        "New Testament Survey",
                        None,
                        "The Gospels, Acts, the Pauline and General Epistles and Revelation, with attention "
                        "to the Kingdom of God, discipleship, apostolic leadership and the early Church.",
                    ),
                ),
            ),
        ),
        SeedYear(
            2,
            "Development of Leadership Competence",
            (
                (
                    _d(
                        "CHL 216",
                        "Contemporary Leadership Theories and Models",
                        "CHL 201",
                        "Trait, behavioural, situational, contingency, transactional, transformational, "
                        "servant, authentic, adaptive, distributed and ethical leadership, read through a "
                        "Christian worldview.",
                    ),
                    _d(
                        "CHL 217",
                        "Transformational Leadership and Mindset Renewal",
                        "CHL 202",
                        "How beliefs, attitudes, motivation and behaviour change: biblical repentance, "
                        "renewal of the mind, cognitive frameworks, paradigm shifts, resistance to change "
                        "and "
                        "sustainable transformation.",
                    ),
                    _d(
                        "PSY 212",
                        "Emotional Intelligence and Leadership Psychology",
                        "PSY 201",
                        "Self-awareness, emotional regulation, empathy, social intelligence, relationship "
                        "management and the psychology of leadership behaviour.",
                    ),
                    _d(
                        "COM 212",
                        "Leadership Communication, Persuasion and Influence",
                        "COM 201",
                        "Persuasive communication, storytelling, rhetoric, negotiation, active listening, "
                        "public speaking, non-verbal communication and ethical influence.",
                    ),
                    _d(
                        "MGT 211",
                        "Principles of Management and Administration",
                        "MGT 201",
                        "Planning, organising, staffing, directing, coordinating, controlling, resource "
                        "management and administrative effectiveness.",
                    ),
                ),
                (
                    _d(
                        "LPD 221",
                        "Team Building, Delegation and Empowerment",
                        "CHL 203",
                        "Team formation, group dynamics, trust, shared responsibility, delegation, talent "
                        "development, performance management and high-performing teams.",
                    ),
                    _d(
                        "LPD 222",
                        "Conflict Resolution, Negotiation and Peacebuilding",
                        "CHL 204",
                        "Causes of conflict, biblical reconciliation, mediation, negotiation, restorative "
                        "approaches, and transforming interpersonal and institutional conflict.",
                    ),
                    _d(
                        "LPD 223",
                        "Discipleship, Coaching and Mentoring",
                        "CHL 205",
                        "Developing leaders on purpose through discipleship, coaching, mentoring, "
                        "apprenticeship, feedback, accountability and intergenerational knowledge transfer.",
                    ),
                    _d(
                        "MGT 222",
                        "Organisational Behaviour and Human Resource Management",
                        "MGT 202",
                        "Workplace behaviour, motivation, recruitment, organisational culture, performance "
                        "appraisal, staff development, labour relations and the ethical treatment of "
                        "workers.",
                    ),
                    _d(
                        "LPR 221",
                        "Leadership Practicum I: People and Community Leadership",
                        "CHL 206",
                        "Supervised leadership in churches, community organisations, schools, charities or "
                        "approved workplaces. 120 hours.",
                    ),
                ),
            ),
        ),
        SeedYear(
            3,
            "Institutional and Societal Transformation",
            (
                (
                    _d(
                        "ORL 311",
                        "Revolutionary Leadership and Institutional Reform",
                        "CHL 301",
                        "Leaders who challenge dysfunctional systems: Jesus’ redefinition of power and "
                        "greatness, biblical reformers, nonviolent transformation, resistance to reform, "
                        "institutional renewal and ethical change strategies.",
                    ),
                    _d(
                        "ORL 312",
                        "Strategic Leadership, Vision and Decision-Making",
                        "CHL 302",
                        "Strategic planning, vision, environmental analysis, scenario planning, "
                        "problem-solving, risk assessment, decision-making and implementation.",
                    ),
                    _d(
                        "SCT 311",
                        "Cultural Transformation and Social Change",
                        "CHL 303",
                        "How cultures form and change: social norms, belief systems, traditions, "
                        "organisational culture, cultural resistance, social movements and Kingdom values.",
                    ),
                    _d(
                        "GOV 311",
                        "Governance, Public Policy and National Development",
                        "GOV 301",
                        "Political institutions, public administration, governance, public policy, "
                        "citizenship, constitutional responsibility, corruption prevention, social justice "
                        "and sustainable national development, with a focus on Africa.",
                    ),
                    _d(
                        "FIN 311",
                        "Financial Management and Biblical Stewardship",
                        "FIN 301",
                        "Budgeting, financial planning, resource mobilisation, financial reporting, "
                        "internal controls, accountability, ethical fundraising and responsible "
                        "stewardship.",
                    ),
                ),
                (
                    _d(
                        "ORL 323",
                        "Crisis Leadership and Leading in Hostile Environments",
                        "CHL 304",
                        "Leading under persecution, political hostility, institutional resistance, economic "
                        "uncertainty, public criticism, betrayal and organisational crisis, drawing on "
                        "Jesus, Daniel, Joseph, Nehemiah and the apostles.",
                    ),
                    _d(
                        "ITL 321",
                        "Innovation, Entrepreneurship and Creative Leadership",
                        "CHL 305",
                        "Creative thinking, entrepreneurship, opportunity identification, innovation "
                        "management, social enterprise, design thinking and sustainable problem-solving.",
                    ),
                    _d(
                        "ITL 322",
                        "Digital Leadership, Technology and Artificial Intelligence",
                        "CHL 306",
                        "Digital leadership and transformation, artificial intelligence, online influence, "
                        "misinformation, data ethics and the responsible use of emerging technologies.",
                    ),
                    _d(
                        "RES 321",
                        "Research Methods in Leadership Studies",
                        "RES 301",
                        "Qualitative, quantitative and mixed-methods research, literature reviews, research "
                        "design, data collection, basic statistics, research ethics and academic reporting.",
                    ),
                    _d(
                        "LPR 322",
                        "Leadership Practicum II: Organisational Leadership",
                        "CHL 307",
                        "Supervised organisational leadership in strategic planning, administration, "
                        "project management, problem-solving, team development and organisational "
                        "improvement. "
                        "180 hours.",
                    ),
                ),
            ),
        ),
        SeedYear(
            4,
            "Leadership Mastery, Legacy and Generational Influence",
            (
                (
                    _d(
                        "ORL 414",
                        "Executive Leadership and Organisational Transformation",
                        "CHL 401",
                        "Senior leadership: executive decision-making, institutional restructuring, "
                        "strategic execution, organisational renewal, board relationships and sustainable "
                        "performance.",
                    ),
                    _d(
                        "SCT 412",
                        "Global Leadership and Cross-Cultural Influence",
                        "CHL 402",
                        "Leading across national, ethnic, religious and cultural boundaries: globalisation, "
                        "cultural intelligence, international cooperation and cross-cultural communication.",
                    ),
                    _d(
                        "LPD 414",
                        "Leadership Succession, Legacy and Generational Development",
                        "CHL 403",
                        "Succession planning, leadership pipelines, institutional continuity, generational "
                        "transitions, legacy building, founder dependency and multiplying leadership "
                        "capacity.",
                    ),
                    _d(
                        "ECL 411",
                        "Ecclesiastical Leadership and Church Governance",
                        "CHL 404",
                        "Church leadership structures, apostolic and pastoral leadership, church "
                        "administration, constitutions, boards, accountability, ministry development, "
                        "safeguarding and denominational governance.",
                    ),
                    _d(
                        "SCT 413",
                        "Social Justice, Community Transformation and Sustainable Development",
                        "CHL 405",
                        "Poverty alleviation, human dignity, community mobilisation, social justice, "
                        "humanitarian responsibility, sustainable development and the Christian leader’s "
                        "role "
                        "in society.",
                    ),
                ),
                (
                    _d(
                        "CHL 428",
                        "Advanced Leadership Philosophy and Contemporary Issues",
                        "CHL 406",
                        "Brings biblical and contemporary scholarship to bear on global challenges, "
                        "ideological conflict, ethical dilemmas, power, identity, institutional trust and "
                        "the "
                        "future of Christian leadership.",
                    ),
                    _d(
                        "ORL 425",
                        "Leadership Consulting and Institutional Development",
                        "CHL 407",
                        "Organisational diagnosis, leadership assessment, institutional audits, change "
                        "management, strategic advisory services, leadership training and consulting "
                        "ethics.",
                    ),
                    _d(
                        "LPR 423",
                        "Leadership Practicum III: Executive and Transformational Leadership",
                        "CHL 408",
                        "Advanced supervised practice: students identify a real leadership challenge, "
                        "design and implement an intervention, and evaluate the outcomes. 300 hours.",
                    ),
                    _d(
                        "RES 422",
                        "Final Research Project and Leadership Transformation Capstone",
                        "RES 402",
                        "Independent research into a significant leadership problem, producing an "
                        "evidence-informed solution with practical application to an organisation, "
                        "institution or community.",
                        credits=6,
                    ),
                ),
            ),
        ),
    ),
)

CURRICULA = [BCPC, BCL]

# letter, min, max, points, meaning, passes, transferable
GRADE_SCALE: list[tuple[str, Decimal, Decimal, Decimal, str, bool, bool]] = [
    ("A", Decimal(90), Decimal(100), Decimal("4.00"), "Excellent", True, True),
    ("B", Decimal(80), Decimal("89.99"), Decimal("3.00"), "Good", True, True),
    ("C", Decimal(70), Decimal("79.99"), Decimal("2.00"), "Satisfactory", True, True),
    ("D", Decimal(60), Decimal("69.99"), Decimal("1.00"), "Pass", True, False),
    ("F", Decimal(0), Decimal("59.99"), Decimal("0.00"), "Fail", False, False),
]
