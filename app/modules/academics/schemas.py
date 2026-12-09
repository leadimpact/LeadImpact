"""Public catalogue responses (snake_case JSON)."""

from pydantic import BaseModel, ConfigDict

from modules.academics.models import AssessmentKind, ContentStatus, DeliveryMode, Level, ResourceKind


class _Out(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class ProgrammeSummary(_Out):
    slug: str
    code: str | None
    major: str
    major_slug: str
    college: str
    college_slug: str
    level: Level
    award_title: str | None
    duration_years: int | None
    total_credits: int | None
    curriculum_published: bool


class CurriculumCourse(_Out):
    code: str
    title: str
    credits: int
    is_core: bool


class CurriculumSemester(_Out):
    semester: int
    credits: int
    courses: list[CurriculumCourse]


class CurriculumYear(_Out):
    year: int
    theme: str | None
    credits: int
    semesters: list[CurriculumSemester]


class ProgrammeDetail(ProgrammeSummary):
    course_count: int
    curriculum_credits: int
    years: list[CurriculumYear]


class CourseUnitOut(_Out):
    position: int
    week: int | None
    title: str
    summary: str | None
    topics: list[str]


class CourseAssessmentOut(_Out):
    name: str
    kind: AssessmentKind
    weight_percent: int
    description: str | None


class CourseResourceOut(_Out):
    kind: ResourceKind
    title: str
    author: str | None
    url: str | None
    is_required: bool


class CoursePlacementOut(_Out):
    programme_slug: str
    programme_code: str | None
    award_title: str | None
    year: int
    semester: int


class PrerequisiteOut(_Out):
    code: str
    title: str


class CourseDetail(_Out):
    code: str
    title: str
    credits: int
    description: str | None
    learning_outcomes: list[str]
    delivery_mode: DeliveryMode | None
    contact_hours: int | None
    content_status: ContentStatus
    prerequisites: list[PrerequisiteOut]
    units: list[CourseUnitOut]
    assessments: list[CourseAssessmentOut]
    resources: list[CourseResourceOut]
    programmes: list[CoursePlacementOut]
