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
  /** Catalogue description, where the curriculum document gives one. */
  description?: string;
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
const d = (code: string, title: string, description: string, credits = 3): CurriculumCourse => ({
  code,
  title,
  credits,
  description,
});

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

/** Bachelor of Christian Leadership — from BCL_Programme_Curriculum.pdf. Year 1 shares five courses with BCPC. */
export const BCL: Curriculum = {
  code: "BCL",
  award: "Bachelor of Christian Leadership",
  level: "bachelor",
  years: [
    {
      year: 1,
      theme: "Formation of the Leader",
      semesters: [
        [
          d("CHL 111", "Introduction to Christian Leadership", "The meaning, nature and responsibilities of Christian leadership: leadership styles, character, servant leadership, vision, communication, teamwork, ethics, mentoring and today’s leadership challenges."),
          d("BIB 111", "Old Testament Survey", "The historical, theological, prophetic and literary foundations of the Old Testament, with attention to covenant, leadership, nation-building, governance and spiritual responsibility."),
          d("SFM 111", "Christian Spiritual Formation", "Prayer, fasting, meditation, worship, Bible study, discernment and Christ-like character: the inner life that sustains leadership and service."),
          d("COM 111", "Academic Writing, Communication and Digital Literacy", "Academic literacy, critical reading, essay writing, referencing, public speaking, presentation skills, digital literacy and responsible communication."),
          d("PSY 111", "Introduction to Psychology", "Personality, motivation, perception, cognition, learning, emotions and social behaviour, and the psychological factors that shape leadership and relationships."),
        ],
        [
          d("CHL 122", "Biblical Foundations of Leadership", "Leadership from Genesis to Revelation, through Abraham, Joseph, Moses, Joshua, Deborah, David, Nehemiah, Daniel, Jesus Christ and the apostles."),
          d("CHL 123", "The Jesus Model of Leadership", "Jesus Christ as a transformational, revolutionary, visionary, servant, strategic and culture-changing leader, traced through the four Gospels and the opening chapters of Acts, including His leadership under hostile conditions. Principal text: The Jesus Model of Leadership."),
          d("CHL 124", "Personal Leadership, Identity and Character Development", "Self-leadership: personal identity, discipline, emotional maturity, integrity, resilience, responsibility, time management and leadership habits."),
          d("CHL 125", "Leadership Philosophy, Ethics and Christian Worldview", "Philosophical foundations, moral reasoning, Christian ethics, worldview formation, competing ideologies, and how beliefs shape leadership behaviour."),
          d("BIB 122", "New Testament Survey", "The Gospels, Acts, the Pauline and General Epistles and Revelation, with attention to the Kingdom of God, discipleship, apostolic leadership and the early Church."),
        ],
      ],
    },
    {
      year: 2,
      theme: "Development of Leadership Competence",
      semesters: [
        [
          d("CHL 216", "Contemporary Leadership Theories and Models", "Trait, behavioural, situational, contingency, transactional, transformational, servant, authentic, adaptive, distributed and ethical leadership, read through a Christian worldview."),
          d("CHL 217", "Transformational Leadership and Mindset Renewal", "How beliefs, attitudes, motivation and behaviour change: biblical repentance, renewal of the mind, cognitive frameworks, paradigm shifts, resistance to change and sustainable transformation."),
          d("PSY 212", "Emotional Intelligence and Leadership Psychology", "Self-awareness, emotional regulation, empathy, social intelligence, relationship management and the psychology of leadership behaviour."),
          d("COM 212", "Leadership Communication, Persuasion and Influence", "Persuasive communication, storytelling, rhetoric, negotiation, active listening, public speaking, non-verbal communication and ethical influence."),
          d("MGT 211", "Principles of Management and Administration", "Planning, organising, staffing, directing, coordinating, controlling, resource management and administrative effectiveness."),
        ],
        [
          d("LPD 221", "Team Building, Delegation and Empowerment", "Team formation, group dynamics, trust, shared responsibility, delegation, talent development, performance management and high-performing teams."),
          d("LPD 222", "Conflict Resolution, Negotiation and Peacebuilding", "Causes of conflict, biblical reconciliation, mediation, negotiation, restorative approaches, and transforming interpersonal and institutional conflict."),
          d("LPD 223", "Discipleship, Coaching and Mentoring", "Developing leaders on purpose through discipleship, coaching, mentoring, apprenticeship, feedback, accountability and intergenerational knowledge transfer."),
          d("MGT 222", "Organisational Behaviour and Human Resource Management", "Workplace behaviour, motivation, recruitment, organisational culture, performance appraisal, staff development, labour relations and the ethical treatment of workers."),
          d("LPR 221", "Leadership Practicum I: People and Community Leadership", "Supervised leadership in churches, community organisations, schools, charities or approved workplaces. 120 hours."),
        ],
      ],
    },
    {
      year: 3,
      theme: "Institutional and Societal Transformation",
      semesters: [
        [
          d("ORL 311", "Revolutionary Leadership and Institutional Reform", "Leaders who challenge dysfunctional systems: Jesus’ redefinition of power and greatness, biblical reformers, nonviolent transformation, resistance to reform, institutional renewal and ethical change strategies."),
          d("ORL 312", "Strategic Leadership, Vision and Decision-Making", "Strategic planning, vision, environmental analysis, scenario planning, problem-solving, risk assessment, decision-making and implementation."),
          d("SCT 311", "Cultural Transformation and Social Change", "How cultures form and change: social norms, belief systems, traditions, organisational culture, cultural resistance, social movements and Kingdom values."),
          d("GOV 311", "Governance, Public Policy and National Development", "Political institutions, public administration, governance, public policy, citizenship, constitutional responsibility, corruption prevention, social justice and sustainable national development, with a focus on Africa."),
          d("FIN 311", "Financial Management and Biblical Stewardship", "Budgeting, financial planning, resource mobilisation, financial reporting, internal controls, accountability, ethical fundraising and responsible stewardship."),
        ],
        [
          d("ORL 323", "Crisis Leadership and Leading in Hostile Environments", "Leading under persecution, political hostility, institutional resistance, economic uncertainty, public criticism, betrayal and organisational crisis, drawing on Jesus, Daniel, Joseph, Nehemiah and the apostles."),
          d("ITL 321", "Innovation, Entrepreneurship and Creative Leadership", "Creative thinking, entrepreneurship, opportunity identification, innovation management, social enterprise, design thinking and sustainable problem-solving."),
          d("ITL 322", "Digital Leadership, Technology and Artificial Intelligence", "Digital leadership and transformation, artificial intelligence, online influence, misinformation, data ethics and the responsible use of emerging technologies."),
          d("RES 321", "Research Methods in Leadership Studies", "Qualitative, quantitative and mixed-methods research, literature reviews, research design, data collection, basic statistics, research ethics and academic reporting."),
          d("LPR 322", "Leadership Practicum II: Organisational Leadership", "Supervised organisational leadership in strategic planning, administration, project management, problem-solving, team development and organisational improvement. 180 hours."),
        ],
      ],
    },
    {
      year: 4,
      theme: "Leadership Mastery, Legacy and Generational Influence",
      semesters: [
        [
          d("ORL 414", "Executive Leadership and Organisational Transformation", "Senior leadership: executive decision-making, institutional restructuring, strategic execution, organisational renewal, board relationships and sustainable performance."),
          d("SCT 412", "Global Leadership and Cross-Cultural Influence", "Leading across national, ethnic, religious and cultural boundaries: globalisation, cultural intelligence, international cooperation and cross-cultural communication."),
          d("LPD 414", "Leadership Succession, Legacy and Generational Development", "Succession planning, leadership pipelines, institutional continuity, generational transitions, legacy building, founder dependency and multiplying leadership capacity."),
          d("ECL 411", "Ecclesiastical Leadership and Church Governance", "Church leadership structures, apostolic and pastoral leadership, church administration, constitutions, boards, accountability, ministry development, safeguarding and denominational governance."),
          d("SCT 413", "Social Justice, Community Transformation and Sustainable Development", "Poverty alleviation, human dignity, community mobilisation, social justice, humanitarian responsibility, sustainable development and the Christian leader’s role in society."),
        ],
        [
          d("CHL 428", "Advanced Leadership Philosophy and Contemporary Issues", "Brings biblical and contemporary scholarship to bear on global challenges, ideological conflict, ethical dilemmas, power, identity, institutional trust and the future of Christian leadership."),
          d("ORL 425", "Leadership Consulting and Institutional Development", "Organisational diagnosis, leadership assessment, institutional audits, change management, strategic advisory services, leadership training and consulting ethics."),
          d("LPR 423", "Leadership Practicum III: Executive and Transformational Leadership", "Advanced supervised practice: students identify a real leadership challenge, design and implement an intervention, and evaluate the outcomes. 300 hours."),
          d("RES 422", "Final Research Project and Leadership Transformation Capstone", "Independent research into a significant leadership problem, producing an evidence-informed solution with practical application to an organisation, institution or community.", 6),
        ],
      ],
    },
  ],
};

export const curriculumCourses = (cur: Curriculum) =>
  cur.years.flatMap((y) => y.semesters.flatMap((s, i) => s.map((course) => ({ ...course, year: y.year, semester: i + 1 }))));

export const sumCredits = (courses: { credits: number }[]) => courses.reduce((n, x) => n + x.credits, 0);
