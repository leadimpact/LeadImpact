import type { LevelId } from "./programs";

/**
 * Published programme curricula, from LIU's own curriculum documents.
 * The back end seeds the same data (app/modules/academics/seed_data/); the site switches to the
 * API (`GET /v1/public/programmes/{code}`) once it is deployed.
 */

export interface CurriculumCourse {
  /** e.g. "CHP 213": year 2, semester 1, third course in the CHP series. */
  code: string;
  title: string;
  credits: number;
}

export interface CurriculumYear {
  year: number;
  /** Theme of the year, e.g. "Foundations". */
  theme: string;
  semesters: [CurriculumCourse[], CurriculumCourse[]];
}

export interface Curriculum {
  /** Programme code, e.g. "BCPC". */
  code: string;
  /** Award title, e.g. "Bachelor of Chaplaincy and Pastoral Care". */
  award: string;
  level: LevelId;
  years: CurriculumYear[];
}

const c = (code: string, title: string, credits = 3): CurriculumCourse => ({ code, title, credits });

/** Bachelor of Chaplaincy and Pastoral Care — from BCPC_Course_Curriculum.pdf. */
export const BCPC: Curriculum = {
  code: "BCPC",
  award: "Bachelor of Chaplaincy and Pastoral Care",
  level: "bachelor",
  years: [
    {
      year: 1,
      theme: "Foundations",
      semesters: [
        [
          c("CHP 111", "Introduction to Chaplaincy"),
          c("BIB 111", "Old Testament Survey"),
          c("COM 111", "Academic Writing, Communication and Digital Literacy"),
          c("SFM 111", "Christian Spiritual Formation"),
          c("PSY 111", "Introduction to Psychology"),
        ],
        [
          c("BIB 122", "New Testament Survey"),
          c("THL 121", "Christian Theology I"),
          c("CHP 122", "Communication, Attentive Listening and Group Facilitation"),
          c("REL 121", "World Religions and African Spiritualities"),
          c("ETH 121", "Christian and Professional Ethics"),
        ],
      ],
    },
    {
      year: 2,
      theme: "Core pastoral practice",
      semesters: [
        [
          c("THL 212", "Christian Theology II, Pneumatology and Liturgical Care"),
          c("CHP 213", "Pastoral Care and Counselling"),
          c("HDP 211", "Human Development Across the Lifespan"),
          c("CUL 211", "Cultural Competence, Diversity and Religious Literacy"),
          c("CFE 211", "Supervised Chaplaincy Field Education I"),
        ],
        [
          c("CRT 221", "Crisis Intervention and Trauma-Informed Care"),
          c("GRF 221", "Grief, Loss, Death and Dying"),
          c("FAM 221", "Family Systems, Marriage and Relationship Care"),
          c("LAW 221", "Chaplaincy Law, Ethics and Safeguarding"),
          c("CFE 222", "Supervised Chaplaincy Field Education II"),
        ],
      ],
    },
    {
      year: 3,
      theme: "Specialised chaplaincy settings",
      semesters: [
        [
          c("HCC 311", "Healthcare and Hospital Chaplaincy"),
          c("BIO 311", "Healthcare Ethics, Hospice and Palliative Care"),
          c("MHA 311", "Mental Health, Addiction and Suicide Prevention"),
          c("SAD 311", "Spiritual Assessment, Care Planning and Documentation"),
          c("CFE 313", "Supervised Clinical Formation III"),
        ],
        [
          c("COR 321", "Prison and Correctional Chaplaincy"),
          c("MIL 321", "Military, Police and Security Chaplaincy"),
          c("EDU 321", "School, University and Youth Chaplaincy"),
          c("DIS 321", "Disaster, Humanitarian and Emergency Chaplaincy"),
          c("CFE 324", "Supervised Clinical Formation IV"),
        ],
      ],
    },
    {
      year: 4,
      theme: "Leadership, research and internship",
      semesters: [
        [
          c("WPC 411", "Workplace, Corporate and Marketplace Chaplaincy"),
          c("PCB 411", "Conflict Transformation, Peacebuilding and Reconciliation"),
          c("LAD 411", "Chaplaincy Leadership, Administration and Quality Improvement"),
          c("RES 411", "Research Methods in Chaplaincy and Spiritual Care"),
          c("INT 411", "Senior Chaplaincy Internship I"),
        ],
        [
          c("CPS 421", "Community, Public Safety and Sports Chaplaincy"),
          c("SUP 421", "Clinical Supervision, Self-Care and Continuing Formation"),
          c("POL 421", "Public Policy, Advocacy and Chaplaincy Regulation"),
          c("CAP 421", "Chaplaincy Research Project and Competency Portfolio"),
          c("INT 422", "Senior Chaplaincy Internship II"),
        ],
      ],
    },
  ],
};

export const curriculumCourses = (cur: Curriculum) =>
  cur.years.flatMap((y) => y.semesters.flatMap((s, i) => s.map((course) => ({ ...course, year: y.year, semester: i + 1 }))));

export const sumCredits = (courses: { credits: number }[]) => courses.reduce((n, x) => n + x.credits, 0);
