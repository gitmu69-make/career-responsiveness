/**
 * Localized Labor Market Dataset for Career Intelligence System
 * Focused on Ghana, Africa, and West African Entry-Level Tech Careers.
 * Developed by ADVMLabs.
 */

export interface LocalJob {
  id: string;
  title: string;
  company: string;
  location: string;
  type: "Full-Time" | "Part-Time" | "Internship" | "Contract";
  source: string;
  salaryMinGHS: number;
  salaryMaxGHS: number;
  description: string;
  requiredSkills: string[];
  preferredSkills: string[];
  certifications: string[];
  lastUpdated: string;
  industry: "Fintech" | "AgriTech" | "HealthTech" | "EdTech" | "Telecom" | "E-Commerce" | "Remote Dev" | "AI & Research";
}

export interface Curriculum {
  university: string;
  program: string;
  courses: {
    code: string;
    title: string;
    level: number; // e.g. 100, 200, 300, 400
    skillsTaught: string[];
    description: string;
  }[];
}

export interface SkillDemandTrend {
  skill: string;
  category: "Languages" | "Frameworks" | "Backend/Cloud" | "Data/AI" | "Soft Skills";
  demandPercentage: number; // % of scanned jobs requiring this
  growthRate: number; // Year-over-year change (%)
  localAverageMonthlySalaryGHS: number;
}

export const LOCAL_JOBS_DB: LocalJob[] = [
  {
    id: "job-001",
    title: "Junior Full-Stack Developer",
    company: "Hubtel Ghana",
    location: "Accra, Greater Accra",
    type: "Full-Time",
    source: "Hubtel Careers (Locally Scraped)",
    salaryMinGHS: 7500,
    salaryMaxGHS: 12000,
    description: "Hubtel is looking for a versatile Full-Stack Engineer. You will join our payment processing and messaging teams to build features for Ghana's leading quick-commerce app. Knowledge of APIs, secure transaction paths, and mobile-responsive frontend platforms is required.",
    requiredSkills: ["React", "Next.js", "C#", ".NET Core", "TypeScript", "SQL Server", "RESTful APIs"],
    preferredSkills: ["Redis", "Docker", "Tailwind CSS", "Unite Testing"],
    certifications: ["None required (practical portfolio prioritised)"],
    lastUpdated: "2026-05-10",
    industry: "Fintech"
  },
  {
    id: "job-002",
    title: "Graduate Soft Engineering Associate",
    company: "Amalitech Ghana",
    location: "Takoradi, Western Region",
    type: "Full-Time",
    source: "Amalitech Graduate recruitment (Direct Portal)",
    salaryMinGHS: 4500,
    salaryMaxGHS: 6500,
    description: "Amalitech provides fully-funded training and global employment pathways for young tech professionals. Our Graduate program prepares Computer Science and IT students for international remote software engineering roles, with primary focus on Agile, modern JavaScript environments, and cloud infrastructures.",
    requiredSkills: ["JavaScript", "React", "Node.js", "Express", "Git", "HTML5 & CSS3", "MySQL"],
    preferredSkills: ["Docker", "MongoDB", "Typescript", "Scrum Methodologies"],
    certifications: ["AWS Certified Cloud Practitioner", "Scrum Master"],
    lastUpdated: "2026-05-18",
    industry: "Remote Dev"
  },
  {
    id: "job-003",
    title: "Junior Data Analyst (AgriTech Division)",
    company: "Farmerline Ghana",
    location: "Kumasi, Ashanti SOHO",
    type: "Contract",
    source: "Farmerline HR Board (Locally Internal Scraped)",
    salaryMinGHS: 6000,
    salaryMaxGHS: 9000,
    description: "Farmerline is digitizing farming communities. We seek a passionate Data Analyst in Kumasi to support our Mergdata platform. You will analyze smallholder farmer yield metrics, credit scores, and supply agent activities. Must be highly competent in SQL, Python, and BI reporting.",
    requiredSkills: ["Python", "SQL", "Pandas", "PostgreSQL", "Power BI", "Data Visualisation", "Microsoft Excel"],
    preferredSkills: ["Numpy", "GIS mapping", "Local languages (Twi / Fante)"],
    certifications: ["Google Data Analytics Professional Certificate"],
    lastUpdated: "2026-05-02",
    industry: "AgriTech"
  },
  {
    id: "job-004",
    title: "Mobile App Developer Internship (Android / iOS)",
    company: "Zeepay Ghana",
    location: "Cantonments, Accra",
    type: "Internship",
    source: "Zeepay Careers (Internship Board)",
    salaryMinGHS: 2500,
    salaryMaxGHS: 4000,
    description: "Zeepay is Ghana's premier remittance-to-mobile-money platform. Join our mobile engineering hub as an intern to maintain regional fintech client apps. You will collaborate on cross-border payments interfaces, flutter widgets, and standard native APIs.",
    requiredSkills: ["Flutter", "Dart", "Firebase Auth", "RESTful APIs", "Git", "REST APIs"],
    preferredSkills: ["Kotlin", "iOS CocoaPods", "State Management (Bloc / Provider)"],
    certifications: ["None"],
    lastUpdated: "2026-05-15",
    industry: "Fintech"
  },
  {
    id: "job-005",
    title: "Junior Cloud Infrastructure Support",
    company: "MTN Ghana",
    location: "Accra, Greater Accra SOHO",
    type: "Full-Time",
    source: "MTN LinkedIn Jobs Scrape",
    salaryMinGHS: 9000,
    salaryMaxGHS: 14000,
    description: "Support MTN MoMo and local network operations. Work alongside high-level system administrators to maintain virtualized nodes, monitor security baselines, and assist in automating manual script deployments on AWS and Azure cloud nodes.",
    requiredSkills: ["Linux CLI", "Python", "AWS", "Bash Scripting", "Networking Basics", "Docker"],
    preferredSkills: ["Ansible", "Kubernetes", "Azure fundamentals", "DevOps Pipelines"],
    certifications: ["AWS Certified Solutions Architect", "CompTIA Network+", "CompTIA Security+"],
    lastUpdated: "2026-05-20",
    industry: "Telecom"
  },
  {
    id: "job-006",
    title: "Junior Software Engineer (Fintech API)",
    company: "expressPay Ghana",
    location: "Ridge, Accra",
    type: "Full-Time",
    source: "expressPay Internal Postings",
    salaryMinGHS: 7000,
    salaryMaxGHS: 11000,
    description: "expressPay is an aggregator of bills and online payments. We want a backend developer with solid API-design principles to implement fast, high-security microservices. Knowledge of relational databases, concurrency patterns, and local Mobile Money (MoMo) integration standards is key.",
    requiredSkills: ["Node.js", "Express", "PostgreSQL", "Redis", "RESTful APIs", "Jest", "Git"],
    preferredSkills: ["Docker", "Google Cloud", "Nginx", "Message Queues"],
    certifications: ["None"],
    lastUpdated: "2026-05-14",
    industry: "Fintech"
  },
  {
    id: "job-007",
    title: "Front-End Developer (UI / DX)",
    company: "mPharma",
    location: "Osu, Accra",
    type: "Full-Time",
    source: "mPharma Jobs Scraper",
    salaryMinGHS: 8000,
    salaryMaxGHS: 13000,
    description: "Help optimize health-tech supply management at mPharma. We are looking for an meticulous UI Engineer to build lightning-fast web applications for pharmacy managers across Sub-Saharan Africa. Deep mastery of Figma to React and Tailwind is expected.",
    requiredSkills: ["React", "TypeScript", "Tailwind CSS", "Figma", "REST APIs", "Vite", "Component Testing"],
    preferredSkills: ["Next.js", "GraphQL", "Storybook", "React Query"],
    certifications: ["None"],
    lastUpdated: "2026-05-19",
    industry: "HealthTech"
  },
  {
    id: "job-008",
    title: "Remote Frontend Engineer (React/Tailwind)",
    company: "GitLab (Africa Dev Hub)",
    location: "Remote (Ghana / West Africa)",
    type: "Full-Time",
    source: "GitLab Remote Careers",
    salaryMinGHS: 14000,
    salaryMaxGHS: 22000,
    description: "Join GitLab's globally distributed growth engineering division. You will design, build, and optimize developer-facing dashboards using React, Tailwind CSS, and TypeScript. Experience working in async remote teams across West African timezone offsets is ideal.",
    requiredSkills: ["React", "TypeScript", "Tailwind CSS", "Git", "RESTful APIs", "GraphQL"],
    preferredSkills: ["Vite", "Jest", "CI/CD Pipelines", "Docker"],
    certifications: ["None required"],
    lastUpdated: "2026-05-21",
    industry: "Remote Dev"
  },
  {
    id: "job-009",
    title: "Associate AI Research Engineer",
    company: "Google AI Ghana",
    location: "Airport City, Accra",
    type: "Full-Time",
    source: "Google Research Careers (Grounded Local)",
    salaryMinGHS: 16000,
    salaryMaxGHS: 25000,
    description: "Google's Accra AI Research laboratory is developing state-of-the-art NLP and agricultural computer vision models tailored for sub-Saharan scenarios. Join as an Associate to help process dataset pipelines, run evaluations, and integrate localized inference routes with Python and cloud setups.",
    requiredSkills: ["Python", "Numpy", "Pandas", "PyTorch", "Git", "Google Cloud", "Data Visualisation"],
    preferredSkills: ["Docker", "Kubernetes", "Machine Learning Basics", "PostgreSQL"],
    certifications: ["None (Academic projects highly valued)"],
    lastUpdated: "2026-05-22",
    industry: "AI & Research"
  },
  {
    id: "job-010",
    title: "Junior Web Developer & IT Instructor",
    company: "Soronko Academy",
    location: "East Legon, Accra",
    type: "Part-Time",
    source: "Soronko Academy Direct Hire",
    salaryMinGHS: 3500,
    salaryMaxGHS: 5500,
    description: "Soronko Academy is a leading EdTech coding institute for women and youth. We seek an Associate Web Developer who can assist in maintaining our student management portal and teach foundational responsive design, HTML5, CSS3, and modern Git workflows to active cohorts.",
    requiredSkills: ["HTML5 & CSS3", "JavaScript", "React", "Git", "Figma", "WordPress"],
    preferredSkills: ["Tailwind CSS", "Node.js", "Agile Basics"],
    certifications: ["None"],
    lastUpdated: "2026-05-08",
    industry: "EdTech"
  },
  {
    id: "job-011",
    title: "Junior DevOps & Systems Associate",
    company: "Canonical (Ubuntu West Africa)",
    location: "Remote (Accra, Ghana)",
    type: "Full-Time",
    source: "Canonical Talent Pipeline",
    salaryMinGHS: 12000,
    salaryMaxGHS: 18000,
    description: "Canonical, the company behind Ubuntu Linux, is seeking remote system-level developers and DevOps assistants. You will handle localized package configurations, test kernels, manage cloud automation runs, and support secure service delivery. Works natively in terminal settings.",
    requiredSkills: ["Linux CLI", "Bash Scripting", "Python", "Docker", "Git", "Networking Basics"],
    preferredSkills: ["Ansible", "Kubernetes", "AWS", "Nginx"],
    certifications: ["AWS Certified Cloud Practitioner", "CompTIA Security+"],
    lastUpdated: "2026-05-17",
    industry: "Remote Dev"
  },
  {
    id: "job-012",
    title: "Junior Inventory Systems Analyst",
    company: "Jumia Ghana",
    location: "Spintex, Accra",
    type: "Full-Time",
    source: "Jumia Careers Portal",
    salaryMinGHS: 5000,
    salaryMaxGHS: 7500,
    description: "Join West Africa's biggest e-commerce marketplace team. You will support our logistics and catalog system pipelines. Optimize inventory tracking systems, write relational SQL schemas, and build administrative dashboards for merchant fulfillment depots.",
    requiredSkills: ["SQL", "Microsoft Excel", "Power BI", "PostgreSQL", "JavaScript", "REST APIs"],
    preferredSkills: ["React", "Python", "Git", "Agile Basics"],
    certifications: ["Google Data Analytics Professional Certificate"],
    lastUpdated: "2026-05-12",
    industry: "E-Commerce"
  },
  {
    id: "job-013",
    title: "Health Database Integrator",
    company: "Redbird Health GH",
    location: "Dzorwulu, Accra",
    type: "Contract",
    source: "Redbird Careers",
    salaryMinGHS: 6500,
    salaryMaxGHS: 9500,
    description: "Redbird is transforming diagnostics in community pharmacies. We seek an Integrator to sync blood-test results, API queries, and SQLite structures across our digital medical records hardware. Deep eye for security, HIPAA requirements, and offline data storage sync.",
    requiredSkills: ["Node.js", "Express", "PostgreSQL", "RESTful APIs", "Git", "Linux CLI"],
    preferredSkills: ["React", "SQL Server", "Docker", "Typescript"],
    certifications: ["AWS Certified Solutions Architect" ],
    lastUpdated: "2026-05-11",
    industry: "HealthTech"
  },
  {
    id: "job-014",
    title: "Junior Supply Chain Tech Engineer",
    company: "Jetstream Africa",
    location: "Tema, Greater Accra",
    type: "Full-Time",
    source: "Jetstream Portal Hire",
    salaryMinGHS: 8500,
    salaryMaxGHS: 12500,
    description: "Jetstream helps African businesses move products across borders. We seek a backend-leaning Junior Engineer to maintain port logistics APIs and shipping data registries. Deep integration with custom fintech payments and freight tracking layers is expected.",
    requiredSkills: ["Node.js", "Express", "MongoDB", "TypeScript", "REST APIs", "Git", "PostgreSQL"],
    preferredSkills: ["Next.js", "Redis", "Docker", "Google Cloud"],
    certifications: ["None required"],
    lastUpdated: "2026-05-15",
    industry: "E-Commerce"
  }
];

export const UNIVERSITY_CURRICULUMS: Curriculum[] = [
  {
    university: "KNUST (Kwame Nkrumah University of Science and Technology)",
    program: "BSc Computer Science",
    courses: [
      {
        code: "CS 151",
        title: "Introduction to Computer Science & Logic",
        level: 100,
        skillsTaught: ["Logic Guards", "Flowcharts", "Basic Algorithms"],
        description: "Introduces boolean logic, algorithmic workflows, binary representations, and foundational logic gates."
      },
      {
        code: "CS 254",
        title: "Programming with C++ & Object-Oriented Principles",
        level: 200,
        skillsTaught: ["C++", "Object-Oriented Programming", "Classes", "Inheritance", "Pointers"],
        description: "Core OOP paradigms using C++, pointers, file streams, memory allocation, and class hierarchies."
      },
      {
        code: "CS 351",
        title: "Data Structures & Algorithms",
        level: 300,
        skillsTaught: ["Data Structures", "Big O Notation", "Linked Lists", "Graphs", "Binary Search Trees", "Sorting Algorithms"],
        description: "Theoretical complexities, stack, queues, dynamic programming, sorting structures, and search algorithms."
      },
      {
        code: "CS 356",
        title: "Database Management Systems",
        level: 300,
        skillsTaught: ["SQL Basics", "Database Schema Design", "ER Diagrams", "Normalization", "Relational Algebra"],
        description: "Practical database models, Structured Query Language (SQL), theory of 3rd Normal Form and transaction ACID rules."
      },
      {
        code: "CS 451",
        title: "Software Engineering Methodologies",
        level: 400,
        skillsTaught: ["Waterfalls", "Agile Basics", "System Modeling", "UML", "Software Testing Basics"],
        description: "Focuses on SDLC models, project management basics, and technical design drawing (UML)."
      },
      {
        code: "CS 453",
        title: "Compiler Construction & Automata",
        level: 400,
        skillsTaught: ["Lexical analysis", "Context free grammars", "Automata theory"],
        description: "Intense academic analysis of compilers, syntax-directed translation, tokenizing, and parsing graphs."
      }
    ]
  },
  {
    university: "University of Ghana, Legon",
    program: "BSc Information Technology",
    courses: [
      {
        code: "DCIT 101",
        title: "Introduction to Computer Science",
        level: 100,
        skillsTaught: ["Basic hardware", "Command prompt basics", "Simple flowcharts"],
        description: "Fundamental architectures of computing, computer evolution, basic input/output operations."
      },
      {
        code: "DCIT 201",
        title: "Computer Programming I",
        level: 200,
        skillsTaught: ["Java Basics", "Loops", "Functions", "Conditional Statements"],
        description: "Basic programming constructs in Java, standard types, compilation process, and simple object design."
      },
      {
        code: "DCIT 301",
        title: "Web Development Technologies",
        level: 300,
        skillsTaught: ["HTML5", "CSS3", "Vanilla JavaScript", "PHP basics"],
        description: "Client-side structural design. Basic PHP server routes, document models, and web styling."
      },
      {
        code: "DCIT 311",
        title: "System Administration & Networks",
        level: 300,
        skillsTaught: ["Networking Basics", "IP Addressing", "Linux commands", "Cisco routers"],
        description: "Physical layers, OSI model layouts, subnets, switches, and core network configurations."
      },
      {
        code: "DCIT 405",
        title: "Information Systems Security",
        level: 400,
        skillsTaught: ["Cryptography basics", "Hashing", "Access control lists", "Firewalls"],
        description: "Symmetric and asymmetric encryption, risk postures, firewalls, and network vulnerability maps."
      }
    ]
  }
];

export const SKILLS_DEMAND_TRENDS: SkillDemandTrend[] = [
  { skill: "React", category: "Frameworks", demandPercentage: 85, growthRate: 14.5, localAverageMonthlySalaryGHS: 8500 },
  { skill: "TypeScript", category: "Languages", demandPercentage: 72, growthRate: 18.2, localAverageMonthlySalaryGHS: 9000 },
  { skill: "Node.js", category: "Backend/Cloud", demandPercentage: 68, growthRate: 11.3, localAverageMonthlySalaryGHS: 8200 },
  { skill: "Next.js", category: "Frameworks", demandPercentage: 65, growthRate: 24.1, localAverageMonthlySalaryGHS: 10000 },
  { skill: "SQL / PostgreSQL", category: "Backend/Cloud", demandPercentage: 78, growthRate: 5.6, localAverageMonthlySalaryGHS: 7800 },
  { skill: "Python", category: "Languages", demandPercentage: 62, growthRate: 15.4, localAverageMonthlySalaryGHS: 8000 },
  { skill: "Flutter / Dart", category: "Languages", demandPercentage: 58, growthRate: 19.8, localAverageMonthlySalaryGHS: 7500 },
  { skill: "AWS", category: "Backend/Cloud", demandPercentage: 45, growthRate: 28.5, localAverageMonthlySalaryGHS: 12000 },
  { skill: "Docker", category: "Backend/Cloud", demandPercentage: 38, growthRate: 21.0, localAverageMonthlySalaryGHS: 9800 },
  { skill: "Data Visualisation", category: "Data/AI", demandPercentage: 42, growthRate: 12.2, localAverageMonthlySalaryGHS: 7500 },
  { skill: "Git", category: "Soft Skills", demandPercentage: 92, growthRate: 3.1, localAverageMonthlySalaryGHS: 6500 },
  { skill: "RESTful APIs", category: "Backend/Cloud", demandPercentage: 88, growthRate: 8.4, localAverageMonthlySalaryGHS: 8000 },
  { skill: "Figma", category: "Soft Skills", demandPercentage: 40, growthRate: 15.0, localAverageMonthlySalaryGHS: 7000 },
  { skill: "C# / .NET Core", category: "Backend/Cloud", demandPercentage: 48, growthRate: 6.2, localAverageMonthlySalaryGHS: 9200 }
];
