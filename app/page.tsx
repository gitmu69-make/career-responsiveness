"use client";

import React, { useState, useEffect } from "react";
import { 
  Building2, 
  MapPin, 
  GraduationCap, 
  TrendingUp, 
  Code, 
  Cpu, 
  User, 
  Briefcase, 
  ChevronRight, 
  CheckCircle, 
  AlertCircle, 
  Layers, 
  Database, 
  Play, 
  Terminal, 
  ArrowRight, 
  HelpCircle, 
  ArrowUpRight, 
  RefreshCw, 
  DollarSign, 
  FileText,
  Search,
  Check,
  Send,
  Lock,
  BookOpen
} from "lucide-react";
import { motion, AnimatePresence } from "motion/react";
import { cn } from "@/lib/utils";
import { 
  LOCAL_JOBS_DB, 
  UNIVERSITY_CURRICULUMS, 
  SKILLS_DEMAND_TRENDS, 
  LocalJob, 
  Curriculum, 
  SkillDemandTrend 
} from "@/lib/local-dataset";

// Pre-defined sample student profiles for single-click loading
interface SampleProfile {
  name: string;
  university: string;
  skills: string[];
  resumeText: string;
}

const SAMPLE_PROFILES: SampleProfile[] = [
  {
    name: "Kofi Owusu-Ansah",
    university: "KNUST (Kwame Nkrumah University of Science and Technology)",
    skills: ["C++", "Java", "SQL Basics", "HTML5", "CSS3", "Git"],
    resumeText: "Third-year Computer Science student at KNUST. Strong foundations in theoretical algorithm analysis, C++ computing, procedural layouts, and basic SQL normalized query drawings. Built a basic library record management program in C++ terminal."
  },
  {
    name: "Ama Mensah",
    university: "University of Ghana, Legon",
    skills: ["Java Basics", "Vanilla JavaScript", "HTML5", "CSS3", "Python", "Data Visualisation"],
    resumeText: "BSc IT Graduate from University of Ghana. Experience with HTML, local form validation, database relationships, and light Python pandas plotting. Seeking to pivot into full-stack backend development and API security."
  },
  {
    name: "Emmanuel Tetteh",
    university: "Self-Taught / Accra SOHO Hub",
    skills: ["React", "TypeScript", "Tailwind CSS", "Node.js", "Express", "Git", "REST APIs"],
    resumeText: "Self-taught Javascript developer based in Accra. Built 3 portfolio projects including a customized billing calculator in React and an express server routing telemetry data. Solid practical skills but lacks formal Computer Science degree."
  }
];

export default function Home() {
  // Navigation & Screen Tabs
  const [activeTab, setActiveTab] = useState<"insights" | "gap" | "chat" | "pipeline">("insights");

  // User Onboarding / Login States
  const [isMounted, setIsMounted] = useState<boolean>(false);
  const [isLoggedIn, setIsLoggedIn] = useState<boolean>(false);
  const [userRole, setUserRole] = useState<"student" | "job-seeker">("student");

  // Onboarding student profile details
  const [studentProfile, setStudentProfile] = useState({
    name: "Kofi Owusu-Ansah",
    university: "KNUST (Kwame Nkrumah University of Science and Technology)",
    course: "BSc Computer Science",
    programs: "Software Engineering Focus",
    currentLevel: "Level 300",
    careerGoals: "Frontend/Backend integration & Cloud APIs at Zeepay & Hubtel"
  });

  // Onboarding job seeker profile details
  const [jobSeekerProfile, setJobSeekerProfile] = useState({
    name: "Emmanuel Tetteh",
    targetJob: "Junior Systems API Developer",
    currentSkills: "React, Node.js, Express, Javascript, SQL Basics, Git",
    certification: "AWS Cloud Practitioner, freeCodeCamp Frontend certificate",
    educationalLevel: "Self-Taught / Accra SOHO Hub"
  });

  // Local State: Jobs and Simulated Scraper Ingestions
  const [jobs, setJobs] = useState<LocalJob[]>(LOCAL_JOBS_DB);
  const [selectedUniversity, setSelectedUniversity] = useState<string>("KNUST (Kwame Nkrumah University of Science and Technology)");
  const [targetJobId, setTargetJobId] = useState<string>("job-001");
  const [selectedIndustry, setSelectedIndustry] = useState<string>("All");
  const [selectedLocationType, setSelectedLocationType] = useState<string>("All");

  // Employability Calculator States
  const [studentName, setStudentName] = useState<string>("");
  const [customSkills, setCustomSkills] = useState<string>("Java, HTML5, CSS3, C++, SQL Basics");
  const [resumeText, setResumeText] = useState<string>("");
  const [isAnalyzing, setIsAnalyzing] = useState<boolean>(false);
  const [analyzerResult, setAnalyzerResult] = useState<any | null>(null);
  const [analyzerError, setAnalyzerError] = useState<string | null>(null);

  // RAG Chat Advisor States
  const [messages, setMessages] = useState<{ sender: "user" | "bot"; text: string; date: string }[]>([
    { 
      sender: "bot", 
      text: "Halo! I am your Gradion Career Mapping Advisor grounded in Ghanaian workforce data. I can tell you exactly what employers like Hubtel, Zeepay, and MTN require, and where your university curriculum gaps might be. Ask me anything!", 
      date: "10:25 AM" 
    }
  ]);
  const [chatInput, setChatInput] = useState<string>("");
  const [isChatting, setIsChatting] = useState<boolean>(false);
  const [chatError, setChatError] = useState<string | null>(null);

  // Web Scraper Simulator States
  const [isScraping, setIsScraping] = useState<boolean>(false);
  const [scrapeStep, setScrapeStep] = useState<number>(0);
  const [scrapedLogs, setScrapedLogs] = useState<string[]>([]);
  const [scrapedJobResult, setScrapedJobResult] = useState<LocalJob | null>(null);
  const [simulatedPrompt, setSimulatedPrompt] = useState<string>("Zeepay junior backend API Engineer");

  // Alert dismiss notifications
  const [infoAlert, setInfoAlert] = useState<boolean>(true);

  // Set mounted state
  useEffect(() => {
    const handle = requestAnimationFrame(() => {
      setIsMounted(true);
    });
    return () => cancelAnimationFrame(handle);
  }, []);

  // Load state from local storage on mount
  useEffect(() => {
    const savedLogin = localStorage.getItem("advm_is_logged_in");
    const savedRole = localStorage.getItem("advm_user_role");
    const savedStudent = localStorage.getItem("advm_student_profile");
    const savedSeeker = localStorage.getItem("advm_seeker_profile");

    let finalRole: "student" | "job-seeker" = "student";
    let finalStudent = {
      name: "Kofi Owusu-Ansah",
      university: "KNUST (Kwame Nkrumah University of Science and Technology)",
      course: "BSc Computer Science",
      programs: "Software Engineering Focus",
      currentLevel: "Level 300",
      careerGoals: "Frontend/Backend integration & Cloud APIs at Zeepay & Hubtel"
    };
    let finalSeeker = {
      name: "Emmanuel Tetteh",
      targetJob: "Junior Systems API Developer",
      currentSkills: "React, Node.js, Express, Javascript, SQL Basics, Git",
      certification: "AWS Cloud Practitioner, freeCodeCamp Frontend certificate",
      educationalLevel: "Self-Taught / Accra SOHO Hub"
    };

    if (savedRole === "student" || savedRole === "job-seeker") {
      finalRole = savedRole as "student" | "job-seeker";
    }

    const timer = setTimeout(() => {
      setUserRole(finalRole);

      if (savedStudent) {
        try {
          const parsed = JSON.parse(savedStudent);
          finalStudent = parsed;
          setStudentProfile(parsed);
        } catch(e){}
      }
      if (savedSeeker) {
        try {
          const parsed = JSON.parse(savedSeeker);
          finalSeeker = parsed;
          setJobSeekerProfile(parsed);
        } catch(e){}
      }

      if (savedLogin === "true") {
        // Set active inputs for analysis alignment
        if (finalRole === "student") {
          setStudentName(finalStudent.name);
          setSelectedUniversity(finalStudent.university);
          setCustomSkills("Java, HTML5, CSS3, C++, SQL Basics, Git, " + finalStudent.programs);
          setResumeText(`Candidate Name: ${finalStudent.name}\nInstitution: ${finalStudent.university}\nCourse: ${finalStudent.course}\nProgram Matrix: ${finalStudent.programs}\nAcademic Level: ${finalStudent.currentLevel}\nCareer Aims: ${finalStudent.careerGoals}`);
        } else {
          setStudentName(finalSeeker.name);
          setSelectedUniversity("Self-Taught / Accra SOHO Hub");
          setCustomSkills(finalSeeker.currentSkills);
          setResumeText(`Candidate Name: ${finalSeeker.name}\nLooking For: ${finalSeeker.targetJob}\nEducational Background: ${finalSeeker.educationalLevel}\nProven Certifications: ${finalSeeker.certification}\nSkilled Techs: ${finalSeeker.currentSkills}`);
        }
        setIsLoggedIn(true);

        // Tailor chat greeting messages
        setMessages([
          {
            sender: "bot",
            text: `Halo ${finalRole === "student" ? finalStudent.name : finalSeeker.name}! I am your Gradion Career Mapping Advisor.\n\nSince you are logged in as a **${finalRole === "student" ? "KNUST/UG Student" : "Professional Job Seeker"}**, I have retrieved and targeted our local Accra workforce databases for your custom parameters:\n\n` + 
                  (finalRole === "student" 
                  ? `• **University**: ${finalStudent.university}\n• **Course**: ${finalStudent.course}\n• **Focus Program**: ${finalStudent.programs}\n• **Level**: ${finalStudent.currentLevel}\n• **Career Goal**: ${finalStudent.careerGoals}` 
                  : `• **Target Job**: ${finalSeeker.targetJob}\n• **Skills**: ${finalSeeker.currentSkills}\n• **Certifications**: ${finalSeeker.certification}\n• **Education**: ${finalSeeker.educationalLevel}`) + 
                  `\n\nAsk me anything! For example, "How can I align my profile to get into Zeepay Ghana?" or "What's the wage gap like for software skills in Accra right now?"`,
            date: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
          }
        ]);
      }
    }, 0);

    return () => clearTimeout(timer);
  }, []);

  // Set selected profile and logs in
  const handleOnboardSubmit = (role: "student" | "job-seeker", studentData: typeof studentProfile, seekerData: typeof jobSeekerProfile) => {
    localStorage.setItem("advm_is_logged_in", "true");
    localStorage.setItem("advm_user_role", role);
    localStorage.setItem("advm_student_profile", JSON.stringify(studentData));
    localStorage.setItem("advm_seeker_profile", JSON.stringify(seekerData));

    setUserRole(role);
    setStudentProfile(studentData);
    setJobSeekerProfile(seekerData);

    const activeName = role === "student" ? studentData.name : seekerData.name;
    setStudentName(activeName);

    if (role === "student") {
      setSelectedUniversity(studentData.university);
      setCustomSkills("Java, HTML5, CSS3, C++, SQL Basics, Git, " + studentData.programs);
      setResumeText(`Candidate Name: ${studentData.name}\nInstitution: ${studentData.university}\nCourse: ${studentData.course}\nProgram Matrix: ${studentData.programs}\nAcademic Level: ${studentData.currentLevel}\nCareer Aims: ${studentData.careerGoals}`);
    } else {
      setSelectedUniversity("Self-Taught / Accra SOHO Hub");
      setCustomSkills(seekerData.currentSkills);
      setResumeText(`Candidate Name: ${seekerData.name}\nLooking For: ${seekerData.targetJob}\nEducational Background: ${seekerData.educationalLevel}\nProven Certifications: ${seekerData.certification}\nSkilled Techs: ${seekerData.currentSkills}`);
    }

    // Reset Advisor Chat with dynamic welcoming greeting
    setMessages([
      {
        sender: "bot",
        text: `Halo ${activeName}! I am your Gradion Career Mapping Advisor.\n\nSince you are logged in as a **${role === "student" ? "KNUST/UG Student" : "Professional Job Seeker"}**, I have retrieved and targeted our local Accra workforce databases for your custom parameters:\n\n` + 
              (role === "student" 
              ? `• **University**: ${studentData.university}\n• **Course**: ${studentData.course}\n• **Focus Program**: ${studentData.programs}\n• **Level**: ${studentData.currentLevel}\n• **Career Goal**: ${studentData.careerGoals}` 
              : `• **Target Job**: ${seekerData.targetJob}\n• **Skills**: ${seekerData.currentSkills}\n• **Certifications**: ${seekerData.certification}\n• **Education**: ${seekerData.educationalLevel}`) + 
              `\n\nAsk me anything! For example, "How can I align my profile to get into Zeepay Ghana?" or "What's the wage gap like for software skills in Accra right now?"`,
        date: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }
    ]);

    setIsLoggedIn(true);
  };

  const handleLogout = () => {
    localStorage.setItem("advm_is_logged_in", "false");
    setIsLoggedIn(false);
  };

  // Auto-fill custom profile helper
  const loadProfile = (profile: SampleProfile) => {
    setStudentName(profile.name);
    setSelectedUniversity(profile.university);
    setCustomSkills(profile.skills.join(", "));
    setResumeText(profile.resumeText);
  };

  // 1. Core API call for Profile Alignment and Gap Calculation
  const handleProfileAnalysis = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsAnalyzing(true);
    setAnalyzerError(null);
    setAnalyzerResult(null);

    const profileData = {
      name: studentName || "Anonymous Student",
      skills: customSkills.split(",").map(s => s.trim()).filter(Boolean),
      resumeText: resumeText || "No resume text uploaded. Theoretical backgrounds only."
    };

    try {
      const response = await fetch("/api/gemini", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          action: "profile-check",
          profileData,
          targetJobId,
          selectedUniversity
        })
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || "Internal Server alignment failure.");
      }
      setAnalyzerResult(data);
    } catch (err: any) {
      console.error(err);
      setAnalyzerError(err.message || "Failed to process RAG database alignment. Is GEMINI_API_KEY set?");
    } finally {
      setIsAnalyzing(false);
    }
  };

  // 2. Core API call for Chat Grounding
  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!chatInput.trim()) return;

    const userMsg = chatInput;
    setChatInput("");
    setMessages(prev => [...prev, { sender: "user", text: userMsg, date: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) }]);
    setIsChatting(true);
    setChatError(null);

    try {
      const response = await fetch("/api/gemini", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          action: "chat",
          userInput: userMsg
        })
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || "Failed to connect to the Career Advisor.");
      }

      setMessages(prev => [...prev, { 
        sender: "bot", 
        text: data.text, 
        date: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) 
      }]);
    } catch (err: any) {
      console.error(err);
      setChatError(err.message || "Advisor went offline. Please check your network or your local developer keys.");
    } finally {
      setIsChatting(false);
    }
  };

  // 3. Automated Web Scraper Simulation pipeline
  const runScrapingPipeline = () => {
    if (isScraping) return;
    setIsScraping(true);
    setScrapeStep(1);
    setScrapedJobResult(null);
    setScrapedLogs([]);

    const companyNames = ["Zeepay Ghana", "Paystack Nigeria", "mPharma", "Amalitech Digital"];
    const chosenCompany = companyNames[Math.floor(Math.random() * companyNames.length)];

    const logs = [
      `[STEP 1] Initializing Gradion Scraper Bot node on ${chosenCompany} Careers...`,
      `[STEP 1] Navigating simulated HTML elements target (xpath: //div/career-job-item)...`,
      `[STEP 2] Success. Retrieved raw payload HTML (length: 4.8KB).`,
      `[STEP 2] Executing Data Processing & NLP Sanitization layer. Normalizing whitespace...`,
      `[STEP 2] Tokenizing raw strings. Extracted skills parameters: RESTful APIs, Flutter, SQL, Node.js`,
      `[STEP 3] Launching Sentence-Transformers local embedding model (simulated dimension: 384-Float)...`,
      `[STEP 3] Formulating dense vector map for target: [0.0384, -0.4902, 0.7281, ... 381 more values]`,
      `[STEP 4] Submitting dense vector matrix payload to Local ChromaDB Repository...`,
      `[STEP 4] ChromaDB indices updated successfully. Calculating cosine similarities with other target job spaces...`,
      `[STEP 5] Database synchronization done! Ready to commit back to active workspace dataset.`
    ];

    let currentLogIndex = 0;
    const interval = setInterval(() => {
      if (currentLogIndex < logs.length) {
        setScrapedLogs(prev => [...prev, logs[currentLogIndex]]);
        currentLogIndex++;
        if (currentLogIndex === 3) setScrapeStep(2);
        if (currentLogIndex === 6) setScrapeStep(3);
        if (currentLogIndex === 8) setScrapeStep(4);
      } else {
        clearInterval(interval);
        setScrapeStep(5);
        setIsScraping(false);

        // Pre-determine industry from scraped company
        let scrapedIndustry: "Fintech" | "AgriTech" | "HealthTech" | "EdTech" | "Telecom" | "E-Commerce" | "Remote Dev" | "AI & Research" = "Fintech";
        if (chosenCompany.toLowerCase().includes("amalitech")) {
          scrapedIndustry = "Remote Dev";
        } else if (chosenCompany.toLowerCase().includes("mpharma")) {
          scrapedIndustry = "HealthTech";
        }

        // Append a new simulated Job description to the local UI cache so trends recalculate
        const newJob: LocalJob = {
          id: `scraped-${Date.now()}`,
          title: "Associate Payments Integrator (FinTech)",
          company: chosenCompany,
          location: "Airport Residential Area, Accra",
          type: "Full-Time",
          source: `${chosenCompany} Direct Scrape (Simulated)`,
          salaryMinGHS: 8000,
          salaryMaxGHS: 11500,
          description: `Simulated live scraped career asset for ${chosenCompany}. Actively looking for a fintech software engineer to link mobile payment systems, support REST API routing pipelines, and design state metrics.`,
          requiredSkills: ["RESTful APIs", "SQL", "TypeScript", "Node.js", "Git"],
          preferredSkills: ["Docker", "Flutter"],
          certifications: ["None"],
          lastUpdated: "Today (Scraped & Grounded)",
          industry: scrapedIndustry
        };

        setScrapedJobResult(newJob);
        // Prepend so it shows in our active job list first
        setJobs(prev => [newJob, ...prev]);
      }
    }, 700);
  };

  const selectPresetOnboard = (presetType: "kofi" | "ama" | "emmanuel" | "rita") => {
    if (presetType === "kofi") {
      setUserRole("student");
      setStudentProfile({
        name: "Kofi Owusu-Ansah",
        university: "KNUST (Kwame Nkrumah University of Science and Technology)",
        course: "BSc Computer Science",
        programs: "Software Engineering Focus",
        currentLevel: "Level 300",
        careerGoals: "Frontend/Backend integration & Cloud APIs at Zeepay & Hubtel"
      });
    } else if (presetType === "ama") {
      setUserRole("student");
      setStudentProfile({
        name: "Ama Mensah",
        university: "University of Ghana, Legon",
        course: "BSc Information Technology",
        programs: "Database Services & Cloud Infrastructure Focus",
        currentLevel: "Level 400",
        careerGoals: "Data Scientist or Cloud Operations Engineer at MTN Ghana"
      });
    } else if (presetType === "emmanuel") {
      setUserRole("job-seeker");
      setJobSeekerProfile({
        name: "Emmanuel Tetteh",
        targetJob: "Junior Systems API Developer",
        currentSkills: "React, Node.js, Express, Javascript, SQL Basics, Git",
        certification: "AWS Cloud Practitioner, freeCodeCamp Frontend certificate",
        educationalLevel: "Self-Taught / Accra SOHO Hub"
      });
    } else if (presetType === "rita") {
      setUserRole("job-seeker");
      setJobSeekerProfile({
        name: "Rita Adobea",
        targetJob: "Fintech API QA Engineer",
        currentSkills: "JavaScript API scripting, Postman, Python, SQL Basics, HTML5",
        certification: "Google IT Support Professional Certificate",
        educationalLevel: "Diploma (Accra Institute of Technology)"
      });
    }
  };

  if (!isMounted) {
    return (
      <div className="h-screen w-full bg-slate-50 flex items-center justify-center font-mono text-xs text-slate-500">
        <div className="flex items-center gap-2">
          <RefreshCw className="w-4 h-4 animate-spin text-indigo-600" />
          <span>Booting Gradion Career Mapping Engine...</span>
        </div>
      </div>
    );
  }

  if (!isLoggedIn) {
    return (
      <div className="min-h-screen w-full bg-[#f8fafc] flex flex-col justify-between font-sans text-slate-900 overflow-y-auto">
        <header className="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-6 shrink-0 shadow-sm">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 bg-indigo-650 rounded flex items-center justify-center text-white font-semibold text-xl">
              <Cpu className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-sm sm:text-base font-bold tracking-tight text-slate-850">
                Gradion Career Mapping Platform
              </h1>
              <p className="text-[9px] sm:text-[10px] text-indigo-600 uppercase tracking-wider font-bold font-mono">Bridging Ambition with West Africa&apos;s Tech Industry</p>
            </div>
          </div>
          <div className="text-xs text-slate-400 font-mono hidden sm:block">
            Accra, Ghana SOHO Tech Corridor
          </div>
        </header>

        <main className="flex-1 flex items-center justify-center p-4 sm:p-8">
          <div className="w-full max-w-2xl bg-white rounded-2xl border border-slate-200 shadow-xl overflow-hidden self-center my-6">
            
            {/* Form Header Banner */}
            <div className="bg-[#0f172a] text-white p-6 relative">
              <div className="absolute top-0 right-0 p-3 text-[9px] font-mono tracking-wider text-indigo-400">
                GRADION SECURE CORE v2.0
              </div>
              <h2 className="text-base sm:text-lg font-bold tracking-tight text-white font-sans">
                Workforce Onboarding Core Gateway
              </h2>
              <p className="text-[11px] mt-1 text-indigo-300 font-mono font-bold uppercase tracking-wide">
                Motto: Bridging Ambition with West Africa&apos;s Tech Industry
              </p>
              <p className="text-[11px] text-slate-400 mt-1.5 leading-relaxed font-sans">
                Connect your unique academic or professional background to evaluate real-time compatibility profiles across diverse industrial sectors, local settings, and international remote options.
              </p>
            </div>

            {/* Simulated preset quick badges */}
            <div className="bg-slate-50 px-6 py-3.5 border-b text-xs text-slate-650 flex flex-wrap gap-2 items-center">
              <span className="font-mono text-[9px] uppercase font-bold text-indigo-600">
                🚀 Instant Test Shortcuts:
              </span>
              <button 
                type="button"
                onClick={() => selectPresetOnboard("kofi")}
                className="text-[10px] font-semibold bg-white border hover:bg-slate-100 hover:border-slate-400 px-2.5 py-1 rounded transition-all cursor-pointer text-slate-700"
              >
                Kofi (KNUST CS Student)
              </button>
              <button 
                type="button"
                onClick={() => selectPresetOnboard("ama")}
                className="text-[10px] font-semibold bg-white border hover:bg-slate-100 hover:border-slate-400 px-2.5 py-1 rounded transition-all cursor-pointer text-slate-700"
              >
                Ama (UG IT Student)
              </button>
              <button 
                type="button"
                onClick={() => selectPresetOnboard("emmanuel")}
                className="text-[10px] font-semibold bg-white border hover:bg-slate-100 hover:border-slate-400 px-2.5 py-1 rounded transition-all cursor-pointer text-slate-700"
              >
                Emmanuel (Self-Taught Job Seeker)
              </button>
              <button 
                type="button"
                onClick={() => selectPresetOnboard("rita")}
                className="text-[10px] font-semibold bg-white border hover:bg-slate-100 hover:border-slate-400 px-2.5 py-1 rounded transition-all cursor-pointer text-slate-700"
              >
                Rita (Diploma QA Seeker)
              </button>
            </div>

            <div className="p-6 space-y-6">
              
              {/* Profile Selector cards */}
              <div>
                <label className="block text-[11px] font-bold text-slate-500 uppercase tracking-widest mb-3 font-mono">
                  Select Your Active Category:
                </label>
                
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <button 
                    type="button"
                    onClick={() => setUserRole("student")}
                    className={cn(
                      "p-4 rounded-xl border text-left transition-all h-24 flex flex-col justify-between cursor-pointer w-full",
                      userRole === "student" 
                        ? "border-slate-900 bg-slate-50/80 shadow-sm" 
                        : "border-slate-200 hover:border-slate-400 hover:bg-slate-50/50"
                    )}
                  >
                    <div className="flex justify-between items-center w-full">
                      <div className="p-1.5 bg-indigo-50 text-indigo-650 rounded-lg">
                        <GraduationCap className="w-5 h-4.5" />
                      </div>
                      {userRole === "student" && (
                        <div className="h-2 w-2 rounded-full bg-indigo-600"></div>
                      )}
                    </div>
                    <div>
                      <div className="text-xs font-extrabold text-slate-950">University Student</div>
                      <div className="text-[10px] text-slate-500 mt-0.5">KNUST, UG Legon, Ashesi CS curriculums</div>
                    </div>
                  </button>

                  <button 
                    type="button"
                    onClick={() => setUserRole("job-seeker")}
                    className={cn(
                      "p-4 rounded-xl border text-left transition-all h-24 flex flex-col justify-between cursor-pointer w-full",
                      userRole === "job-seeker" 
                        ? "border-slate-900 bg-slate-50/80 shadow-sm" 
                        : "border-slate-200 hover:border-slate-400 hover:bg-slate-50/50"
                    )}
                  >
                    <div className="flex justify-between items-center w-full">
                      <div className="p-1.5 bg-emerald-50 text-emerald-650 rounded-lg">
                        <Briefcase className="w-5 h-4.5" />
                      </div>
                      {userRole === "job-seeker" && (
                        <div className="h-2 w-2 rounded-full bg-emerald-600"></div>
                      )}
                    </div>
                    <div>
                      <div className="text-xs font-extrabold text-slate-950">Active Job Seeker</div>
                      <div className="text-[10px] text-slate-500 mt-0.5">Professional, self-taught, or IT graduate</div>
                    </div>
                  </button>
                </div>
              </div>

              {/* Core form fields */}
              <form 
                onSubmit={(e) => {
                  e.preventDefault();
                  handleOnboardSubmit(userRole, studentProfile, jobSeekerProfile);
                }} 
                className="space-y-4"
              >
                
                {userRole === "student" ? (
                  <motion.div 
                    initial={{ opacity: 0, y: 5 }} 
                    animate={{ opacity: 1, y: 0 }} 
                    className="space-y-4"
                  >
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <div>
                        <label className="block text-xs font-bold text-slate-700 uppercase mb-1">
                          Full Student Name
                        </label>
                        <input 
                          type="text"
                          required
                          value={studentProfile.name}
                          onChange={(e) => setStudentProfile(prev => ({ ...prev, name: e.target.value }))}
                          placeholder="e.g. Samuel Boateng"
                          className="w-full text-xs p-2.5 bg-slate-50 border border-slate-200 rounded-lg outline-none font-medium text-slate-900 focus:bg-white focus:border-slate-400"
                        />
                      </div>

                      <div>
                        <label className="block text-xs font-bold text-slate-700 uppercase mb-1">
                          University Affiliation
                        </label>
                        <select
                          value={studentProfile.university}
                          onChange={(e) => setStudentProfile(prev => ({ ...prev, university: e.target.value }))}
                          className="w-full text-xs p-2.5 bg-slate-50 border border-slate-200 rounded-lg outline-none font-medium text-slate-900 focus:bg-white focus:border-slate-400"
                        >
                          <option value="KNUST (Kwame Nkrumah University of Science and Technology)">KNUST CS</option>
                          <option value="University of Ghana, Legon">University of Ghana IT</option>
                          <option value="Ashesi University">Ashesi CS</option>
                          <option value="Accra Institute of Technology (AIT)">Accra Institute of Tech (AIT)</option>
                          <option value="Self-Taught Computer Science">Other / Self-Guided</option>
                        </select>
                      </div>
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <div>
                        <label className="block text-xs font-bold text-slate-700 uppercase mb-1">
                          Course / Degree Outline
                        </label>
                        <input 
                          type="text"
                          required
                          value={studentProfile.course}
                          onChange={(e) => setStudentProfile(prev => ({ ...prev, course: e.target.value }))}
                          placeholder="e.g. BSc Computer Science"
                          className="w-full text-xs p-2.5 bg-slate-50 border border-slate-200 rounded-lg outline-none text-slate-900 font-medium focus:bg-white focus:border-slate-400"
                        />
                      </div>

                      <div>
                        <label className="block text-xs font-bold text-slate-700 uppercase mb-1">
                          Programs Focus / Specialty
                        </label>
                        <input 
                          type="text"
                          required
                          value={studentProfile.programs}
                          onChange={(e) => setStudentProfile(prev => ({ ...prev, programs: e.target.value }))}
                          placeholder="e.g. Software Engineering Focus"
                          className="w-full text-xs p-2.5 bg-slate-50 border border-slate-200 rounded-lg outline-none text-slate-900 font-medium focus:bg-white focus:border-slate-400"
                        />
                      </div>
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <div>
                        <label className="block text-xs font-bold text-slate-700 uppercase mb-1">
                          Current Level
                        </label>
                        <select
                          value={studentProfile.currentLevel}
                          onChange={(e) => setStudentProfile(prev => ({ ...prev, currentLevel: e.target.value }))}
                          className="w-full text-xs p-2.5 bg-slate-50 border border-slate-200 rounded-lg outline-none focus:bg-white focus:border-slate-400 text-slate-900"
                        >
                          <option value="Level 100">Level 100 (Freshman)</option>
                          <option value="Level 200">Level 200 (Sophomore)</option>
                          <option value="Level 300">Level 300 (Junior)</option>
                          <option value="Level 400">Level 400 (Senior)</option>
                        </select>
                      </div>

                      <div>
                        <label className="block text-xs font-bold text-slate-700 uppercase mb-1">
                          Target Career Goals
                        </label>
                        <input 
                          type="text"
                          required
                          value={studentProfile.careerGoals}
                          onChange={(e) => setStudentProfile(prev => ({ ...prev, careerGoals: e.target.value }))}
                          placeholder="e.g. Lead API Engineer at Hubtel"
                          className="w-full text-xs p-2.5 bg-slate-50 border border-slate-200 rounded-lg outline-none text-slate-900 font-medium focus:bg-white focus:border-slate-400"
                        />
                      </div>
                    </div>
                  </motion.div>
                ) : (
                  <motion.div 
                    initial={{ opacity: 0, y: 5 }} 
                    animate={{ opacity: 1, y: 0 }} 
                    className="space-y-4"
                  >
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <div>
                        <label className="block text-xs font-bold text-slate-700 uppercase mb-1">
                          Full Name
                        </label>
                        <input 
                          type="text"
                          required
                          value={jobSeekerProfile.name}
                          onChange={(e) => setJobSeekerProfile(prev => ({ ...prev, name: e.target.value }))}
                          placeholder="e.g. Emmanuel Tetteh"
                          className="w-full text-xs p-2.5 bg-slate-50 border border-slate-200 rounded-lg outline-none font-medium text-slate-900 focus:bg-white focus:border-slate-400"
                        />
                      </div>

                      <div>
                        <label className="block text-xs font-bold text-slate-700 uppercase mb-1">
                          Target Job Looking For
                        </label>
                        <input 
                          type="text"
                          required
                          value={jobSeekerProfile.targetJob}
                          onChange={(e) => setJobSeekerProfile(prev => ({ ...prev, targetJob: e.target.value }))}
                          placeholder="e.g. Junior Systems Backend Developer"
                          className="w-full text-xs p-2.5 bg-slate-50 border border-slate-200 rounded-lg outline-none font-medium text-slate-900 focus:bg-white focus:border-slate-400"
                        />
                      </div>
                    </div>

                    <div>
                      <label className="block text-xs font-bold text-slate-700 uppercase mb-1 flex justify-between">
                        <span>Current Skills</span>
                        <span className="text-[10px] text-slate-400 font-mono tracking-tight font-normal">Comma Separated</span>
                      </label>
                      <textarea
                        rows={2}
                        required
                        value={jobSeekerProfile.currentSkills}
                        onChange={(e) => setJobSeekerProfile(prev => ({ ...prev, currentSkills: e.target.value }))}
                        placeholder="e.g. React, Tailwind, SQL, Node, Git, API"
                        className="w-full text-xs p-2.5 bg-slate-55 border border-slate-200 rounded-lg outline-none text-slate-900 font-mono focus:bg-white focus:border-slate-400"
                      ></textarea>
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <div>
                        <label className="block text-xs font-bold text-slate-700 uppercase mb-1">
                          Professional Certifications
                        </label>
                        <input 
                          type="text"
                          required
                          value={jobSeekerProfile.certification}
                          onChange={(e) => setJobSeekerProfile(prev => ({ ...prev, certification: e.target.value }))}
                          placeholder="e.g. AWS Cloud Practitioner, Google IT Support"
                          className="w-full text-xs p-2.5 bg-slate-55 border border-slate-200 rounded-lg outline-none text-slate-900 font-medium focus:bg-white focus:border-slate-400"
                        />
                      </div>

                      <div>
                        <label className="block text-xs font-bold text-slate-700 uppercase mb-1">
                          Educational level
                        </label>
                        <input 
                          type="text"
                          required
                          value={jobSeekerProfile.educationalLevel}
                          onChange={(e) => setJobSeekerProfile(prev => ({ ...prev, educationalLevel: e.target.value }))}
                          placeholder="e.g. Diploma, BSc CS, Self-Taught"
                          className="w-full text-xs p-2.5 bg-slate-55 border border-slate-200 rounded-lg outline-none text-slate-900 font-medium focus:bg-white focus:border-slate-400"
                        />
                      </div>
                    </div>
                  </motion.div>
                )}

                <div className="pt-4">
                  <button
                    type="submit"
                    className="w-full py-3 bg-slate-950 text-white hover:bg-slate-800 rounded-xl font-bold text-xs transition-colors flex items-center justify-center gap-2 cursor-pointer shadow-md shadow-slate-950/20 uppercase font-mono tracking-wider"
                  >
                    <span>Access Gradion Platform Core</span>
                    <ArrowRight className="w-4 h-4 text-indigo-400" />
                  </button>
                </div>
              </form>

            </div>

          </div>
        </main>

        <footer className="h-10 bg-slate-100 border-t border-slate-200 px-6 flex items-center justify-between shrink-0 font-mono text-[10px] text-slate-500 select-none">
          <span>Local Instance Nodes: STABLE</span>
          <span>© 2026 Gradion • Bridging Ambition with West Africa&apos;s Tech Industry</span>
        </footer>
      </div>
    );
  }

  return (
    <div className="h-screen w-full bg-[#f8fafc] flex flex-col font-sans overflow-hidden text-slate-900">
      
      {/* Top Navigation Header */}
      <header className="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-6 shrink-0 shadow-sm z-50">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 bg-indigo-650 rounded flex items-center justify-center text-white font-semibold text-xl shadow-xs">
            <Cpu className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-sm sm:text-base font-bold tracking-tight text-slate-800 flex items-center gap-1.5 font-sans">
              Gradion Career Mapping Platform <span className="text-indigo-600 bg-indigo-50 border border-indigo-100 text-[9px] uppercase font-bold tracking-wider font-mono px-1.5 py-0.2 rounded">v2</span>
            </h1>
            <p className="text-[9px] sm:text-[10px] text-indigo-600 uppercase tracking-wider font-extrabold font-mono">Bridging Ambition with West Africa&apos;s Tech Industry</p>
          </div>
        </div>

        <div className="flex items-center space-x-4 sm:space-x-6">
          <div className="flex items-center space-x-2 bg-emerald-50 border border-emerald-100 text-emerald-800 px-3 py-1.5 rounded-md">
            <span className="w-2 h-2 bg-emerald-500 rounded-full animate-pulse"></span>
            <span className="text-xs font-semibold font-mono">Local RAG Engine: Active</span>
          </div>
          
          <div className="hidden sm:block h-8 w-[1px] bg-slate-200"></div>

          <div className="flex items-center space-x-3 text-left">
            <div className="text-right hidden sm:block">
              <p className="text-xs font-semibold text-slate-700">
                {userRole === "student" ? studentProfile.name : jobSeekerProfile.name}
              </p>
              <p className="text-[10px] text-slate-450 font-mono">
                {userRole === "student" 
                  ? `${studentProfile.currentLevel} • Student` 
                  : `${jobSeekerProfile.educationalLevel.split(" / ")[0]} • Job Seeker`}
              </p>
            </div>
            <div className="w-10 h-10 bg-indigo-50 border border-indigo-100 rounded-full flex items-center justify-center text-indigo-600 shadow-inner">
              <User className="w-5 h-5" />
            </div>
            <button 
              onClick={handleLogout}
              className="text-[10px] font-bold text-slate-500 hover:text-red-700 font-mono bg-slate-50 border border-slate-200 px-2.2 py-1.5 rounded cursor-pointer transition-colors"
              title="Reset profile and open onboarding gating screen"
            >
              Sign Out
            </button>
          </div>
        </div>
      </header>

      {/* Main Application Body Split */}
      <div className="flex-1 flex overflow-hidden min-h-0 bg-[#F8FAFC]">
        {/* Navigation Sidebar */}
        <aside className="w-64 bg-slate-900 text-slate-300 flex flex-col p-4 shrink-0 border-r border-slate-950">
          <nav className="space-y-1 md:flex-1">
            <div className="text-[10px] text-slate-500 font-bold uppercase tracking-wider mb-3 px-3">Intelligence Center</div>
            
            <button
              onClick={() => setActiveTab("insights")}
              className={cn(
                "w-full flex items-center space-x-3 px-3 py-2.5 rounded-md transition-all text-xs font-semibold text-left cursor-pointer",
                activeTab === "insights" ? "bg-indigo-600 text-white font-bold shadow-md shadow-indigo-600/20" : "hover:bg-slate-800 text-slate-400 hover:text-white"
              )}
            >
              <TrendingUp className="w-4.5 h-4.5" />
              <span>Labor Market Analytics</span>
            </button>

            <button
              onClick={() => setActiveTab("gap")}
              className={cn(
                "w-full flex items-center space-x-3 px-3 py-2.5 rounded-md transition-all text-xs font-semibold text-left cursor-pointer",
                activeTab === "gap" ? "bg-indigo-600 text-white font-bold shadow-md shadow-indigo-600/20" : "hover:bg-slate-800 text-slate-400 hover:text-white"
              )}
            >
              <Layers className="w-4.5 h-4.5" />
              <span>Skill Gap Analysis</span>
            </button>

            <button
              onClick={() => setActiveTab("chat")}
              className={cn(
                "w-full flex items-center space-x-3 px-3 py-2.5 rounded-md transition-all text-xs font-semibold text-left cursor-pointer",
                activeTab === "chat" ? "bg-indigo-600 text-white font-bold shadow-md shadow-indigo-600/20" : "hover:bg-slate-800 text-slate-400 hover:text-white"
              )}
            >
              <Cpu className="w-4.5 h-4.5" />
              <span>RAG AI Advisor</span>
            </button>

            <button
              onClick={() => setActiveTab("pipeline")}
              className={cn(
                "w-full flex items-center space-x-3 px-3 py-2.5 rounded-md transition-all text-xs font-semibold text-left cursor-pointer",
                activeTab === "pipeline" ? "bg-indigo-600 text-white font-bold shadow-md shadow-indigo-600/20" : "hover:bg-slate-800 text-slate-400 hover:text-white"
              )}
            >
              <Database className="w-4.5 h-4.5" />
              <span>RAG pipeline Debugger</span>
            </button>
          </nav>

          <div className="mt-auto p-4 bg-slate-800/50 border border-slate-800 rounded-lg">
            <p className="text-[10px] font-bold text-slate-400 mb-2 uppercase tracking-wide font-mono">System Health</p>
            <div className="flex items-center justify-between text-[11px] mb-1.5 text-slate-350">
              <span>Job Data Indexed</span>
              <span className="text-white font-bold font-mono">4,120</span>
            </div>
            <div className="w-full bg-slate-705 h-1.5 rounded-full overflow-hidden">
              <div className="bg-indigo-550 h-full w-4/5"></div>
            </div>
          </div>
        </aside>

        {/* Content Viewport */}
        <main className="flex-1 flex flex-col p-6 space-y-6 overflow-y-auto min-h-0 bg-[#F8FAFC]">
          
          {/* Key Stats Summary Row */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 shrink-0">
            <div className="bg-white p-4.5 rounded-xl border border-slate-205 shadow-2xs hover:shadow-xs transition-shadow">
              <p className="text-[10px] font-bold text-slate-450 uppercase mb-1 font-mono tracking-wider">Employability Score</p>
              <div className="flex items-baseline space-x-2">
                <h2 className="text-3xl font-extrabold text-slate-850 tracking-tight">64%</h2>
                <span className="text-xs text-emerald-600 font-bold bg-emerald-50 border border-emerald-100 px-1.5 py-0.5 rounded-md">+8% mo/mo</span>
              </div>
              <p className="text-[10px] text-slate-400 mt-2 font-mono">Vs. Market Demand in Accra</p>
            </div>

            <div className="bg-white p-4.5 rounded-xl border border-slate-205 shadow-2xs hover:shadow-xs transition-shadow">
              <p className="text-[10px] font-bold text-slate-450 uppercase mb-1 font-mono tracking-wider">Market-Gap Skills</p>
              <h2 className="text-3xl font-extrabold text-slate-850 tracking-tight">12</h2>
              <p className="text-[10px] text-slate-400 mt-2 font-mono">FastAPI, React, ChromaDB, SQL</p>
            </div>

            <div className="bg-white p-4.5 rounded-xl border border-slate-205 shadow-2xs hover:shadow-xs transition-shadow">
              <p className="text-[10px] font-bold text-slate-455 uppercase mb-1 font-mono tracking-wider">Top Hiring Area</p>
              <h2 className="text-2xl font-bold text-slate-850 tracking-tight pt-0.5">Fintech Hubs</h2>
              <p className="text-[10px] text-slate-400 mt-1.5 font-mono">Accra North & Kumasi corridors</p>
            </div>

            <div className="bg-white p-4.5 rounded-xl border border-slate-205 shadow-2xs hover:shadow-xs transition-shadow">
              <p className="text-[10px] font-bold text-slate-450 uppercase mb-1 font-mono tracking-wider">Demand Outlook</p>
              <div className="flex items-center mt-2">
                <div className="h-2.5 w-full bg-slate-100 rounded-full flex overflow-hidden">
                  <div className="bg-emerald-500 w-1/4"></div>
                  <div className="bg-indigo-500 w-1/2"></div>
                  <div className="bg-slate-300 w-1/4"></div>
                </div>
              </div>
              <p className="text-[10px] text-slate-400 mt-2 font-mono">Strong Growth in Junior Roles</p>
            </div>
          </div>

          <AnimatePresence>
            {infoAlert && (
              <motion.div 
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, height: 0 }}
                className="bg-sky-50 border border-sky-100 rounded-xl text-sky-905 px-4 py-3 text-xs sm:text-sm flex justify-between items-center shadow-2xs shrink-0"
              >
                <div className="flex items-center gap-2 px-1 w-full">
                  <AlertCircle className="w-5 h-5 text-sky-600 flex-shrink-0" />
                  <span>
                    <strong>System Concept:</strong> Our local RAG database is populated from Ghanaian job listings (MTN, Hubtel, Zeepay) and university course modules. Predictions are calculated using semantic similarities against this localized dataset. Code updates and Gemini actions are secure on the server.
                  </span>
                  <button 
                    onClick={() => setInfoAlert(false)} 
                    className="ml-auto text-sky-500 hover:text-sky-850 font-bold transition-colors cursor-pointer"
                  >
                    Dismiss
                  </button>
                </div>
              </motion.div>
            )}
          </AnimatePresence>

          {/* Startup Strategy Pitch / Header Banner */}
          <section id="advm-hero" className="bg-white rounded-xl border border-slate-205 p-6 sm:p-8 shadow-sm flex flex-col md:flex-row justify-between gap-6 overflow-hidden relative shrink-0">
            <div className="absolute right-0 top-0 w-1/3 h-full bg-gradient-to-l from-slate-50 to-white -z-10 opacity-60"></div>
            <div className="max-w-2xl">
              <span className="text-[11px] uppercase tracking-widest font-mono text-indigo-600 bg-indigo-50 px-2.5 py-1 rounded-md font-semibold">
                Addressing the Employability Deficit
              </span>
              <h2 className="text-xl sm:text-2.5xl font-extrabold tracking-tight text-slate-905 mt-3 leading-tight">
                Aligning Curriculum Blueprint with West African Tech Hiring Demand
              </h2>
              <p className="text-slate-600 text-xs sm:text-sm mt-3 leading-relaxed">
                Ghanaian computer science curriculums provide excellent foundational logic but frequently miss the micro-frameworks (Next.js, Dart, Node cloud infrastructure) demanded by local industries and international remote employers. Gradion Career Mapping Platform acts as the local RAG-powered translation layer, guiding students to complete targeted portfolio sprints.
              </p>

              <div className="flex flex-wrap gap-4 mt-6">
                <div className="bg-[#f8fafc] border border-slate-200 rounded-md py-2.5 px-4 font-mono text-center flex-1 min-w-[140px]">
                  <div className="text-xl font-bold text-slate-950">{jobs.length}</div>
                  <div className="text-[10px] text-slate-500 uppercase mt-0.5">Scraped Local Jobs</div>
                </div>
                <div className="bg-[#f8fafc] border border-slate-200 rounded-md py-2.5 px-4 font-mono text-center flex-1 min-w-[140px]">
                  <div className="text-xl font-bold text-slate-950">2 Programs</div>
                  <div className="text-[10px] text-slate-500 uppercase mt-0.5">University Blueprints</div>
                </div>
                <div className="bg-[#f8fafc] border border-slate-200 rounded-md py-2.5 px-4 font-mono text-center flex-1 min-w-[140px]">
                  <div className="text-xl font-bold text-slate-950">92% Match</div>
                  <div className="text-[10px] text-slate-500 uppercase mt-0.5">Highest Skill Demand</div>
                </div>
              </div>
            </div>

            <div className="md:w-80 bg-[#0f172a] text-slate-350 p-5 rounded-lg text-xs font-mono flex flex-col justify-between border border-slate-800 shadow-xl">
              <div className="space-y-3">
                <div className="flex justify-between items-center border-b border-slate-800 pb-2">
                  <span className="text-slate-400 font-bold uppercase tracking-wider text-[10px]">FOUNDER BUSINESS ENGINE</span>
                  <span className="text-indigo-400 font-bold">CAMPUS SAAS</span>
                </div>
                <p className="text-[11px] leading-relaxed text-slate-400">
                  <strong>University SaaS Model:</strong> Provides academic deans with direct real-time telemetry on course performance matching commercial needs (e.g. KNUST vs Legon graduates employability index maps).
                </p>
                <p className="text-[11px] leading-relaxed text-slate-400">
                  <strong>Premium Talent Pipeline:</strong> Placements directly integrated into HR desks for Hubtel, MTN & Zeepay.
                </p>
              </div>
              <div className="mt-4 pt-2.5 border-t border-slate-800 flex justify-between items-center text-[10px] text-slate-500 bg-slate-950/40 p-2 rounded">
                <span>FOUNDER TARGET REVENUE</span>
                <span className="text-emerald-400 font-bold">$180K MVP Focus</span>
              </div>
            </div>
          </section>

        {/* ============================================================== */}
        {/* TAB 1: LABOR MARKET WORKFORCE DEMAND INSIGHTS                 */}
        {/* ============================================================== */}
        {activeTab === "insights" && (
          <motion.div 
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="grid grid-cols-1 lg:grid-cols-3 gap-8"
          >
            
            {/* Real-time demand statistics custom SVG visualizer */}
            <div className="lg:col-span-2 bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
              <div className="flex md:flex-row flex-col justify-between items-start md:items-center gap-4 border-b pb-4 mb-4">
                <div>
                  <h3 className="font-bold text-slate-950 text-base flex items-center gap-2">
                    <TrendingUp className="w-5 h-5 text-indigo-600" />
                    Ghanaian Tech Labor-Market demand trends
                  </h3>
                  <p className="text-xs text-slate-500 mt-1">
                    Locally aggregated analytics based on direct jobs scanned in Accra, SOHO hubs, & remote gateways.
                  </p>
                </div>
                <div className="text-xs text-slate-400 font-mono italic">
                  Refreshed Hourly
                </div>
              </div>

              {/* Graphical representation (Custom horizontal SVG progress indicators mapped beautifully) */}
              <div className="space-y-4">
                {SKILLS_DEMAND_TRENDS.sort((a,b) => b.demandPercentage - a.demandPercentage).map((item) => (
                  <div key={item.skill} className="group">
                    <div className="flex justify-between items-center text-xs mb-1">
                      <span className="font-semibold text-slate-800 flex items-center gap-1.5">
                        <span className="w-1.5 h-1.5 rounded-full bg-slate-900"></span>
                        {item.skill}
                        <span className="text-[10px] text-slate-400 font-mono bg-slate-105 border px-1.5 py-0.2 rounded">
                          {item.category}
                        </span>
                      </span>
                      <span className="font-mono text-slate-500 flex items-center gap-2">
                        <span>{item.demandPercentage}% Demand</span>
                        <span className="text-emerald-600 bg-emerald-50 text-[10px] px-1 py-0.2 rounded font-semibold flex items-center">
                          +{item.growthRate}% YoY
                        </span>
                      </span>
                    </div>
                    
                    {/* Gauge Track */}
                    <div className="w-full h-2.5 bg-slate-100 rounded-full overflow-hidden relative">
                      <div 
                        style={{ width: `${item.demandPercentage}%` }}
                        className={cn(
                          "h-full rounded-full transition-all duration-500",
                          item.demandPercentage >= 80 ? "bg-slate-950" :
                          item.demandPercentage >= 60 ? "bg-slate-700" :
                          "bg-indigo-600"
                        )}
                      ></div>
                    </div>

                    <div className="flex justify-end gap-2 text-[10px] text-slate-400 mt-0.5 uppercase font-mono">
                      <span>Avg Monthly Pay: </span>
                      <span className="text-slate-700 font-semibold">{item.localAverageMonthlySalaryGHS.toLocaleString()} GHS</span>
                    </div>
                  </div>
                ))}
              </div>

              <div className="mt-6 border-t pt-4 text-xs text-slate-500 flex justify-between items-center">
                <span>Total aggregated indices database sources: <strong>Hiring portals, LinkedIn Ghana & Zeepay careers site.</strong></span>
                <button 
                  onClick={() => {
                    setActiveTab("pipeline");
                    runScrapingPipeline();
                  }}
                  className="text-xs text-indigo-600 hover:text-indigo-850 font-semibold flex items-center gap-1 cursor-pointer"
                >
                  Configure Parser API
                  <ChevronRight className="w-3.5 h-3.5" />
                </button>
              </div>
            </div>

            {/* List of active scraped jobs */}
            <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm h-fit">
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 mb-4 border-b pb-4">
                <div>
                  <h3 className="font-bold text-slate-950 text-sm flex items-center gap-2">
                    <Briefcase className="w-4 h-4 text-slate-700" />
                    Market Job Listings ({
                      jobs.filter((job) => {
                        const matchesIndustry = selectedIndustry === "All" || job.industry === selectedIndustry;
                        const isRemote = job.location.toLowerCase().includes("remote");
                        const matchesLocation = selectedLocationType === "All" ||
                          (selectedLocationType === "Remote" && isRemote) ||
                          (selectedLocationType === "Local" && !isRemote);
                        return matchesIndustry && matchesLocation;
                      }).length
                    })
                  </h3>
                  <p className="text-[10px] text-slate-500 mt-0.5">Filter across multiple African tech ecosystems & remote settings</p>
                </div>
                <div className="flex gap-1">
                  {["All", "Remote", "Local"].map((type) => (
                    <button
                      key={type}
                      type="button"
                      onClick={() => setSelectedLocationType(type)}
                      className={`text-[9px] font-mono font-bold uppercase tracking-wider px-2 py-1 rounded transition-all cursor-pointer border ${
                        selectedLocationType === type
                          ? "bg-slate-950 text-white border-slate-950 shadow-xs"
                          : "bg-slate-50 text-slate-600 border-slate-200 hover:bg-slate-100/80 hover:text-slate-800"
                      }`}
                    >
                      {type === "All" ? "🌍 Global" : type === "Remote" ? "🏠 Remote" : "📍 Local Offs"}
                    </button>
                  ))}
                </div>
              </div>

              {/* Multi-Industry Badges Panel */}
              <div className="mb-4">
                <span className="text-[9px] font-mono text-slate-400 uppercase tracking-widest block mb-2 font-semibold">Select Industry Sector:</span>
                <div className="flex flex-wrap gap-1">
                  {["All", "Fintech", "AgriTech", "HealthTech", "EdTech", "Telecom", "E-Commerce", "Remote Dev", "AI & Research"].map((cat) => {
                    const count = jobs.filter((job) => cat === "All" || job.industry === cat).length;
                    return (
                      <button
                        key={cat}
                        type="button"
                        onClick={() => setSelectedIndustry(cat)}
                        className={`text-[10px] whitespace-nowrap px-2 py-1 rounded-md transition-all cursor-pointer font-medium flex items-center gap-1.5 border ${
                          selectedIndustry === cat
                            ? "bg-indigo-600 text-white border-indigo-600 font-semibold shadow-xs"
                            : "bg-slate-50 text-slate-600 border-slate-150 hover:bg-slate-100/80 hover:text-slate-900"
                        }`}
                      >
                        <span>{cat === "All" ? "⭐ All Sectors" : cat}</span>
                        <span className={`text-[8px] font-mono font-bold px-1 rounded ${
                          selectedIndustry === cat ? "bg-indigo-700 text-white" : "bg-slate-200 text-slate-600"
                        }`}>{count}</span>
                      </button>
                    );
                  })}
                </div>
              </div>

              <div className="space-y-4 max-h-[460px] overflow-y-auto pr-1">
                {jobs.filter((job) => {
                  const matchesIndustry = selectedIndustry === "All" || job.industry === selectedIndustry;
                  const isRemote = job.location.toLowerCase().includes("remote");
                  const matchesLocation = selectedLocationType === "All" ||
                    (selectedLocationType === "Remote" && isRemote) ||
                    (selectedLocationType === "Local" && !isRemote);
                  return matchesIndustry && matchesLocation;
                }).length === 0 ? (
                  <div className="text-center py-10 px-4 border border-dashed border-slate-200 rounded-lg">
                    <p className="text-xs text-slate-500 font-mono font-bold">No vacancy profiles active in this filter.</p>
                    <button
                      type="button"
                      onClick={() => {
                        setSelectedIndustry("All");
                        setSelectedLocationType("All");
                      }}
                      className="mt-3 text-[10px] text-indigo-600 font-bold hover:underline font-mono uppercase cursor-pointer"
                    >
                      Reset All Filters ↺
                    </button>
                  </div>
                ) : (
                  jobs.filter((job) => {
                    const matchesIndustry = selectedIndustry === "All" || job.industry === selectedIndustry;
                    const isRemote = job.location.toLowerCase().includes("remote");
                    const matchesLocation = selectedLocationType === "All" ||
                      (selectedLocationType === "Remote" && isRemote) ||
                      (selectedLocationType === "Local" && !isRemote);
                    return matchesIndustry && matchesLocation;
                  }).map((job) => (
                    <div 
                      key={job.id} 
                      className={`p-3 border rounded-lg transition-all cursor-pointer relative hover:shadow-xs ${
                        targetJobId === job.id 
                          ? "border-indigo-600 bg-indigo-50/20" 
                          : "hover:border-slate-400 bg-white"
                      }`}
                      onClick={() => {
                        setTargetJobId(job.id);
                        setActiveTab("gap");
                      }}
                    >
                      <div className="flex justify-between items-start gap-2">
                        <h4 className="font-bold text-xs text-slate-950 hover:underline hover:text-indigo-900 leading-tight">
                          {job.title}
                        </h4>
                        <div className="flex items-center gap-1.5 flex-shrink-0">
                          <span className={`text-[8px] font-mono leading-none tracking-wide font-extrabold uppercase px-1.5 py-0.5 rounded-sm border ${
                            job.industry === "Fintech" ? "bg-amber-50 text-amber-700 border-amber-200" :
                            job.industry === "AgriTech" ? "bg-emerald-50 text-emerald-700 border-emerald-200" :
                            job.industry === "HealthTech" ? "bg-red-50 text-red-700 border-red-200" :
                            job.industry === "EdTech" ? "bg-blue-50 text-blue-700 border-blue-200" :
                            job.industry === "Telecom" ? "bg-purple-50 text-purple-700 border-purple-200" :
                            job.industry === "Remote Dev" ? "bg-indigo-50 text-indigo-700 border-indigo-200" :
                            job.industry === "E-Commerce" ? "bg-pink-50 text-pink-700 border-pink-200" :
                            "bg-slate-50 text-slate-700 border-slate-200"
                          }`}>
                            {job.industry}
                          </span>
                          <span className="text-[9px] font-mono whitespace-nowrap px-1.5 py-0.2 rounded border bg-slate-50 text-slate-500">
                            {job.type}
                          </span>
                        </div>
                      </div>
                      
                      <div className="flex items-center gap-2 text-[11px] text-slate-500 mt-1">
                        <span className="font-medium text-slate-700">{job.company}</span>
                        <span>•</span>
                        <span className="flex items-center gap-0.5">
                          <MapPin className="w-3 h-3 text-slate-400" />
                          {job.location}
                        </span>
                      </div>

                      <p className="text-[11px] text-slate-600 mt-2 line-clamp-2 leading-relaxed">
                        {job.description}
                      </p>

                      <div className="flex flex-wrap gap-1 mt-2.5">
                        {job.requiredSkills.slice(0, 4).map(skill => (
                          <span key={skill} className="text-[9px] font-mono bg-slate-100 text-slate-800 px-1.5 py-0.2 rounded">
                            {skill}
                          </span>
                        ))}
                        {job.requiredSkills.length > 4 && (
                          <span className="text-[9px] font-mono text-slate-400">+{job.requiredSkills.length - 4} more</span>
                        )}
                      </div>

                      <div className="mt-3 flex justify-between items-center text-[10px] pt-2 border-t border-dotted font-mono">
                        <span className="text-slate-500">Avg Wage Index:</span>
                        <span className="text-slate-800 font-semibold">GHS {job.salaryMinGHS.toLocaleString()} - {job.salaryMaxGHS.toLocaleString()}</span>
                      </div>
                    </div>
                  ))
                )}
              </div>

              <div className="mt-4 bg-slate-50 rounded-lg p-3.5 border text-xs text-slate-600">
                <p className="font-semibold text-slate-950 flex items-center gap-1.5">
                  <GraduationCap className="w-4 h-4 text-indigo-600" />
                  Academic Mismatch Note:
                </p>
                <p className="mt-1 text-[11px]">
                  Most local universities do not teach state management or modern REST architectures directly. When compared to Zeepay or Hubtel requirements, the baseline theoretical courses (like DCIT-301, CS-254) are often 3 to 4 years behind the market requirements.
                </p>
              </div>
            </div>

          </motion.div>
        )}

        {/* ============================================================== */}
        {/* TAB 2: SYSTEM PROFILE CO-PARSER / GAP ANALYZER                */}
        {/* ============================================================== */}
        {activeTab === "gap" && (
          <motion.div 
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="grid grid-cols-1 lg:grid-cols-5 gap-8"
          >
            
            {/* Student details form */}
            <div className="lg:col-span-2 bg-white rounded-xl border border-slate-200 p-6 shadow-sm h-fit">
              <h3 className="font-bold text-slate-950 text-base border-b pb-3 flex items-center gap-2">
                <Layers className="w-5 h-5 text-indigo-600" />
                Gap Metric Input Config
              </h3>

              {/* Dynamic Logged in profile alert */}
              <div className="my-4 p-3.5 bg-indigo-50/50 border border-indigo-100 rounded-lg text-xs leading-relaxed text-indigo-900">
                <span className="font-extrabold block uppercase tracking-wide text-[9px] text-indigo-700 font-mono">
                  🔑 Session Role: {userRole === "student" ? "🧑‍🎓 University Student" : "💼 Professional Job Seeker"}
                </span>
                <p className="mt-1 font-semibold text-slate-800">
                  Account: <strong>{userRole === "student" ? studentProfile.name : jobSeekerProfile.name}</strong>
                </p>
                <p className="text-[10px] text-slate-500 mt-0.5 font-mono">
                  {userRole === "student" ? studentProfile.university : jobSeekerProfile.educationalLevel}
                </p>
                <button 
                  type="button" 
                  onClick={() => {
                    if (userRole === "student") {
                      setStudentName(studentProfile.name);
                      setSelectedUniversity(studentProfile.university);
                      setCustomSkills(studentProfile.programs + ", Java, HTML5, CSS3, SQL Basics, Git");
                      setResumeText(`Candidate Name: ${studentProfile.name}\nInstitution: ${studentProfile.university}\nCourse: ${studentProfile.course}\nProgram Focus: ${studentProfile.programs}\nAcademic Level: ${studentProfile.currentLevel}\nCareer Aims: ${studentProfile.careerGoals}`);
                    } else {
                      setStudentName(jobSeekerProfile.name);
                      setSelectedUniversity("Self-Taught / Accra SOHO Hub");
                      setCustomSkills(jobSeekerProfile.currentSkills);
                      setResumeText(`Candidate Name: ${jobSeekerProfile.name}\nLooking For: ${jobSeekerProfile.targetJob}\nEducational Background: ${jobSeekerProfile.educationalLevel}\nProven Certifications: ${jobSeekerProfile.certification}\nSkilled Techs: ${jobSeekerProfile.currentSkills}`);
                    }
                  }}
                  className="mt-2 text-[10px] text-indigo-600 hover:text-indigo-850 font-bold underline font-mono cursor-pointer uppercase text-left block"
                >
                  Reload Profile Data Into Inputs ↺
                </button>
              </div>

              {/* Load a sample Profile shortcuts */}
              <div className="mb-6">
                <span className="text-[10px] text-slate-400 font-mono uppercase block mb-2">
                  ⚡ Pre-Fill Simulated Student Profile Shortcuts
                </span>
                <div className="flex flex-col gap-2">
                  {SAMPLE_PROFILES.map((prof) => (
                    <button
                      key={prof.name}
                      type="button"
                      onClick={() => loadProfile(prof)}
                      className={cn(
                        "text-left p-2.5 rounded-lg border text-xs transition-all hover:bg-slate-50 cursor-pointer",
                        studentName === prof.name ? "border-slate-950 bg-slate-50/50" : "border-slate-200"
                      )}
                    >
                      <div className="font-bold text-slate-900">{prof.name}</div>
                      <div className="text-[10px] text-slate-500 mt-0.5">{prof.university} • {prof.skills.slice(0, 4).join(", ")}</div>
                    </button>
                  ))}
                </div>
              </div>

              <form onSubmit={handleProfileAnalysis} className="space-y-4">
                
                <div>
                  <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1">
                    {userRole === "student" ? "Student Full Name" : "Candidate / Job Seeker Name"}
                  </label>
                  <input 
                    type="text"
                    required
                    value={studentName}
                    onChange={(e) => setStudentName(e.target.value)}
                    placeholder="Enter student name (e.g. Samuel Boateng)"
                    className="w-full text-xs p-2.5 bg-slate-50 border border-slate-200 rounded-md focus:border-slate-950 focus:bg-white outline-none font-medium"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1">
                    {userRole === "student" ? "Source University Course Outline" : "Primary Educational Background Source"}
                  </label>
                  <select 
                    value={selectedUniversity}
                    onChange={(e) => setSelectedUniversity(e.target.value)}
                    className="w-full text-xs p-2.5 bg-slate-50 border border-slate-200 rounded-md focus:border-slate-950 focus:bg-white outline-none"
                  >
                    {UNIVERSITY_CURRICULUMS.map((u) => (
                      <option key={u.university} value={u.university}>
                        {u.university} ({u.program})
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1 flex justify-between">
                    <span>{userRole === "student" ? "Demonstrated Skill Tags" : "Demonstrated & Proven Tech Skills"}</span>
                    <span className="text-[10px] text-slate-400 uppercase font-mono">Comma Separated</span>
                  </label>
                  <textarea 
                    rows={2}
                    required
                    value={customSkills}
                    onChange={(e) => setCustomSkills(e.target.value)}
                    placeholder="e.g. HTML5, Java, C++, MySQL, logic analysis"
                    className="w-full text-xs p-2.5 bg-slate-50 border border-slate-200 rounded-md focus:border-slate-950 focus:bg-white outline-none font-mono"
                  ></textarea>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1">
                    Target Employer Profile Role
                  </label>
                  <select 
                    value={targetJobId}
                    onChange={(e) => setTargetJobId(e.target.value)}
                    className="w-full text-xs p-2.5 bg-slate-50 border border-slate-200 rounded-md focus:border-slate-950 focus:bg-white outline-none"
                  >
                    {jobs.map((j) => (
                      <option key={j.id} value={j.id}>
                        {j.company} - {j.title} (Wage: GHS {j.salaryMinGHS.toLocaleString()} - {j.salaryMaxGHS.toLocaleString()}/mo)
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1">
                    {userRole === "student" ? "Student CV / Summary Highlight" : "Job Candidate CV / Summary Highlight"}
                  </label>
                  <textarea 
                    rows={3}
                    value={resumeText}
                    onChange={(e) => setResumeText(e.target.value)}
                    placeholder="Paste a brief summary of student projects, certificates, or self-taught learning blocks here..."
                    className="w-full text-xs p-2.5 bg-slate-50 border border-slate-200 rounded-md focus:border-slate-950 focus:bg-white outline-none leading-relaxed"
                  ></textarea>
                </div>

                <button
                  type="submit"
                  disabled={isAnalyzing}
                  className="w-full py-3 bg-slate-950 text-white rounded-md font-bold text-xs hover:bg-slate-800 transition-all flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50"
                >
                  {isAnalyzing ? (
                    <>
                      <RefreshCw className="w-4 h-4 animate-spin" />
                      Analyzing Grounded Core Gaps...
                    </>
                  ) : (
                    <>
                      <Cpu className="w-4 h-4" />
                      Generate Match Gap Analytics
                    </>
                  )}
                </button>
              </form>
            </div>

            {/* Results output section */}
            <div className="lg:col-span-3 space-y-6">
              
              {!analyzerResult && !isAnalyzing && (
                <div className="bg-white border rounded-xl p-8 text-center text-slate-550 flex flex-col items-center justify-center h-full min-h-[350px]">
                  <Layers className="w-12 h-12 text-slate-300 mb-3" />
                  <h4 className="font-bold text-slate-900 text-sm">Waiting For Alignment Analysis</h4>
                  <p className="text-xs text-slate-500 max-w-sm mt-1 mb-4">
                    Fill out the student course metrics or click one of the pre-fill shortcuts on the left to evaluate compatibility.
                  </p>
                  <div className="text-[10px] font-mono uppercase text-slate-400 bg-slate-50 border px-3 py-1.5 rounded">
                    Uses Server-Side Gemini RAG Reasoning
                  </div>
                </div>
              )}

              {isAnalyzing && (
                <div className="bg-white border rounded-xl p-8 text-slate-550 flex flex-col items-center justify-center h-full min-h-[350px] space-y-4">
                  <div className="p-3 bg-slate-105 rounded-full border border-slate-200 animate-spin">
                    <RefreshCw className="w-6 h-6 text-slate-900" />
                  </div>
                  <div className="text-center space-y-1">
                    <h4 className="font-bold text-slate-900 text-sm">Running Grounded Predictive Models</h4>
                    <p className="text-xs text-slate-500">Evaluating KNUST Core CS 351/356 structure against Zeepay platform APIs...</p>
                  </div>
                  <div className="w-48 h-2.5 bg-slate-100 rounded-full overflow-hidden relative">
                    <div className="h-full bg-slate-950 animate-pulse w-3/4"></div>
                  </div>
                </div>
              )}

              {analyzerError && (
                <div className="bg-red-50 border border-red-200 rounded-xl p-6 text-center text-red-800 space-y-2">
                  <AlertCircle className="w-8 h-8 text-red-600 mx-auto" />
                  <h4 className="font-extrabold text-sm">RAG Database Alignment Restricton</h4>
                  <p className="text-xs max-w-md mx-auto">{analyzerError}</p>
                  <div className="text-[11px] font-mono text-red-500 bg-white/50 p-2 rounded max-w-sm mx-auto">
                    Note: Ensure your GEMINI_API_KEY is configured in the AI Studio Secrets tab.
                  </div>
                </div>
              )}

              {analyzerResult && !isAnalyzing && (
                <motion.div 
                  initial={{ opacity: 0, scale: 0.98 }}
                  animate={{ opacity: 1, scale: 1 }}
                  className="space-y-6"
                >
                  
                  {/* Summary Metric Score */}
                  <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
                    <div className="flex justify-between items-center border-b pb-4 mb-4">
                      <div>
                        <h3 className="font-bold text-slate-950 text-sm">
                          {studentName || "Kofi Owusu-Ansah"} vs {jobs.find(j => j.id === targetJobId)?.company} - {jobs.find(j => j.id === targetJobId)?.title}
                        </h3>
                        <p className="text-[11px] text-slate-500 mt-0.5 uppercase tracking-wider font-mono">
                          University Source Courseware alignment score
                        </p>
                      </div>
                      <span className="text-[10px] font-mono bg-slate-100 px-2 py-0.5 text-slate-600 rounded">
                        Grounded Predictor v2
                      </span>
                    </div>

                    <div className="flex flex-col sm:flex-row items-center gap-6">
                      <div className="relative flex-shrink-0 w-28 h-28 rounded-full border-4 border-slate-100 flex items-center justify-center bg-slate-50">
                        <div className="text-center">
                          <span className="text-3xl font-extrabold text-slate-950 tracking-tight">
                            {analyzerResult.employabilityScore}
                          </span>
                          <span className="text-xs text-slate-400 font-bold block">% Fit</span>
                        </div>
                      </div>

                      <div className="space-y-2 text-xs text-slate-600 flex-1">
                        <div className="font-bold text-slate-800 uppercase text-[10px] tracking-wider text-slate-900">
                          ALIGNMENT STATUS KEY
                        </div>
                        <p>
                          An Employability Score of <strong>{analyzerResult.employabilityScore}%</strong> indicates that this student possesses the fundamental computer science logic (e.g. variables, basic schemas, sorting algorithms) but has critical technology mismatches.
                        </p>
                        <p className="font-semibold text-slate-900">
                          Primary Mismatch Point: {analyzerResult.missingSkills?.slice(0,2).join(", ") || "Cloud Microservices, Next.js"}
                        </p>
                      </div>
                    </div>
                  </div>

                  {/* Skills matching breakdown */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    
                    {/* Proven Matched Skills */}
                    <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
                      <h4 className="font-bold text-[11px] uppercase tracking-wider text-emerald-700 flex items-center gap-1.5 mb-3">
                        <CheckCircle className="w-4 h-4 text-emerald-600" />
                        Matched Core Skills ({analyzerResult.matchedSkills?.length || 0})
                      </h4>
                      <div className="flex flex-wrap gap-1.5">
                        {analyzerResult.matchedSkills?.length > 0 ? (
                          analyzerResult.matchedSkills.map((skill: string) => (
                            <span key={skill} className="text-xs font-mono bg-emerald-55 text-emerald-800 px-2.5 py-1 rounded border border-emerald-200">
                              {skill}
                            </span>
                          ))
                        ) : (
                          <div className="text-[11px] text-slate-400 italic">No exact technological match found. Strong logical background exists theoretical only.</div>
                        )}
                      </div>
                    </div>

                    {/* Unmet Core Skills (GAP) */}
                    <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
                      <h4 className="font-bold text-[11px] uppercase tracking-wider text-red-700 flex items-center gap-1.5 mb-3">
                        <AlertCircle className="w-4 h-4 text-red-600" />
                        Unmet Hiring Gaps ({analyzerResult.missingSkills?.length || 0})
                      </h4>
                      <div className="flex flex-wrap gap-1.5">
                        {analyzerResult.missingSkills?.length > 0 ? (
                          analyzerResult.missingSkills.map((skill: string) => (
                            <span key={skill} className="text-xs font-mono bg-red-55 text-red-800 px-2.5 py-1 rounded border border-red-200">
                              {skill}
                            </span>
                          ))
                        ) : (
                          <div className="text-[11px] text-slate-450 italic">Excellent! Key technology requirements match the candidate&apos;s active list.</div>
                        )}
                      </div>
                    </div>

                  </div>

                  {/* Curriculum Gaps */}
                  <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
                    <h4 className="text-xs font-bold text-slate-900 uppercase tracking-widest block mb-2 border-b pb-2">
                      🎓 WHERE THE UNIVERSITY CURRICULUM BLUEPRINT FAILS DIRECTLY
                    </h4>
                    <ul className="space-y-2">
                      {analyzerResult.curriculumUnmetGaps?.map((gap: string, i: number) => (
                        <li key={i} className="text-xs text-slate-650 flex items-start gap-2">
                          <span className="w-2.5 h-2.5 rounded-full bg-slate-900 flex-shrink-0 mt-0.5"></span>
                          <span>{gap}</span>
                        </li>
                      ))}
                    </ul>
                  </div>

                  {/* Targeted Online Certification Recommendations */}
                  <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
                    <h4 className="text-xs font-bold text-indigo-750 uppercase tracking-widest block mb-2 border-b pb-2">
                      ⭐ RECOMMENDED WORKFORCE CERTIFICATION PATHWAYS
                    </h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-3">
                      {analyzerResult.certrecommendations?.map((cert: string, i: number) => (
                        <div key={i} className="p-3 bg-indigo-50/50 border border-indigo-100 rounded-lg flex items-center gap-2.5">
                          <Check className="w-4 h-4 text-indigo-600 flex-shrink-0" />
                          <span className="text-xs text-slate-800 font-bold">{cert}</span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Custom Portfolio project recommended */}
                  <div className="bg-slate-900 text-slate-350 border border-slate-800 rounded-xl p-6 shadow-sm">
                    <h4 className="text-xs font-bold font-mono uppercase tracking-widest text-indigo-400 block mb-2 flex justify-between">
                      <span>🔨 PERSONALIZED BRIDGING PORTFOLIO SPRINTS</span>
                      <span className="bg-slate-950 text-[9px] text-[#ef4444] border px-2 py-0.5 rounded border-slate-800">CTO SPEC</span>
                    </h4>
                    
                    <p className="text-[11px] text-slate-400 mb-4 font-mono leading-relaxed">
                      To offset the lack of real commercial experience, student founders should build full-stack, state-authoritative integrations and open-source them on Github. Base your portfolio on the specific mock outline below:
                    </p>

                    <div className="space-y-4">
                      {analyzerResult.portfolioProjectIdeas?.map((proj: any, index: number) => (
                        <div key={index} className="p-4 bg-slate-950/80 border border-slate-850 rounded-lg">
                          <div className="flex justify-between items-center">
                            <h5 className="font-bold text-white text-xs">{proj.title}</h5>
                            <span className="text-[9px] uppercase font-mono text-emerald-400 bg-emerald-900/40 px-2 py-0.5 rounded">
                              Recommended Sprint
                            </span>
                          </div>
                          
                          <p className="text-[11px] text-slate-400 mt-2 leading-relaxed">
                            {proj.description}
                          </p>
                          
                          <div className="flex flex-wrap gap-1.5 mt-3 pt-2.5 border-t border-slate-850/60">
                            <span className="text-[9px] font-mono text-slate-500 uppercase mt-0.5">Stack:</span>
                            {proj.techStackList?.map((tech: string) => (
                              <span key={tech} className="text-[9px] font-mono text-slate-300 bg-slate-800 px-1.5 py-0.2 rounded">
                                {tech}
                              </span>
                            ))}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                </motion.div>
              )}

            </div>

          </motion.div>
        )}

        {/* ============================================================== */}
        {/* TAB 3: EVIDENCE-BASED RAG AI CONSULTING DESK                   */}
        {/* ============================================================== */}
        {activeTab === "chat" && (
          <motion.div 
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="grid grid-cols-1 lg:grid-cols-4 gap-8"
          >
            
            {/* Quick grounding suggestions cards */}
            <div className="lg:col-span-1 space-y-4 h-fit">
              <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
                <h4 className="font-bold text-slate-900 text-xs uppercase tracking-wider mb-3">
                  Grounded Advisor Suggestions
                </h4>
                <p className="text-xs text-slate-500 leading-relaxed mb-4">
                  The model generates responses backed directly by our locally cached job description parameters from Zeepay, Hubtel, mPharma, and KNUST Computer Science blueprints.
                </p>

                <div className="space-y-2">
                  <span className="text-[10px] text-slate-400 font-mono uppercase block">
                    Tap to ask advisor:
                  </span>
                  
                  <button 
                    onClick={() => setChatInput("What exact tools does Hubtel require that aren't taught at KNUST?")}
                    className="w-full text-left p-2 hover:bg-slate-50 rounded border text-xs text-slate-700 font-medium transition-colors cursor-pointer"
                  >
                    &quot;What exact tools does Hubtel require that aren&apos;t taught at KNUST?&quot;
                  </button>

                  <button 
                    onClick={() => setChatInput("Compare University of Ghana DCIT 301 to Farmerline's Data Analyst requirements.")}
                    className="w-full text-left p-2 hover:bg-slate-50 rounded border text-xs text-slate-700 font-medium transition-colors cursor-pointer"
                  >
                    &quot;Compare Legon IT DCIT 301 to Farmerline&apos;s Data requirements.&quot;
                  </button>

                  <button 
                    onClick={() => setChatInput("What projects do you recommend for a student wanting to apply to Zeepay?")}
                    className="w-full text-left p-2 hover:bg-slate-50 rounded border text-xs text-slate-700 font-medium transition-colors cursor-pointer"
                  >
                    &quot;What projects should I build to apply to Zeepay Ghana?&quot;
                  </button>
                </div>
              </div>

              <div className="bg-[#0b1329] text-slate-450 p-4 rounded-xl border border-slate-800 text-xs font-mono space-y-2">
                <div className="flex items-center gap-1.5 text-indigo-400">
                  <Database className="w-4 h-4" />
                  <span>RAG PARADISE INDEX</span>
                </div>
                <p className="text-[10px] text-slate-420">
                  Internal grounding prevents LLM hallucinations. Standard public chat engines will suggest generic internet tools like PyTorch or Kubernetes which are virtually irrelevant for entry-level Accra payments roles requiring high familiarity with basic MoMo aggregator APIs.
                </p>
              </div>
            </div>

            {/* Main conversational interface */}
            <div className="lg:col-span-3 bg-white rounded-xl border border-slate-200 shadow-sm flex flex-col h-[520px] overflow-hidden">
              
              {/* Header inside chat */}
              <div className="p-4 bg-slate-50 border-b border-slate-200 flex justify-between items-center">
                <div className="flex items-center gap-2.5">
                  <div className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse"></div>
                  <div>
                    <h3 className="font-bold text-slate-900 text-xs">Gradion Local Advisory Node</h3>
                    <p className="text-[9px] text-slate-500 font-mono tracking-wider">SECURED VIA GEMINI CLIENT API</p>
                  </div>
                </div>
                
                <button 
                  onClick={() => setMessages([
                    { sender: "bot", text: "Dialogue history cleared. Ask me what specific tech platforms are actively hiring in Ghana right now.", date: "Just now" }
                  ])}
                  className="text-[10px] uppercase font-mono text-slate-500 hover:text-slate-950 hover:underline cursor-pointer"
                >
                  Clear Dialogue
                </button>
              </div>

              {/* Message scroll container */}
              <div className="flex-1 p-4 overflow-y-auto space-y-4">
                {messages.map((msg, i) => (
                  <div 
                    key={i} 
                    className={cn(
                      "flex flex-col max-w-[85%] rounded-xl p-3.5 text-xs shadow-sm",
                      msg.sender === "user" 
                        ? "bg-slate-950 text-white ml-auto rounded-tr-none" 
                        : "bg-slate-105 border border-slate-200 text-slate-800 mr-auto rounded-tl-none leading-relaxed"
                    )}
                  >
                    {/* Render raw response text or styling */}
                    <div className="whitespace-pre-line">
                      {msg.text}
                    </div>
                    <span 
                      className={cn(
                        "text-[9px] font-mono mt-1.5 block text-right",
                        msg.sender === "user" ? "text-slate-400" : "text-slate-450"
                      )}
                    >
                      {msg.date}
                    </span>
                  </div>
                ))}

                {isChatting && (
                  <div className="bg-slate-55 border text-slate-600 rounded-xl mr-auto rounded-tl-none p-3 max-w-[60%] flex items-center gap-2 text-xs font-mono">
                    <span className="w-1.5 h-1.5 rounded-full bg-slate-900 animate-bounce"></span>
                    <span className="w-1.5 h-1.5 rounded-full bg-slate-900 animate-bounce delay-100"></span>
                    <span className="w-1.5 h-1.5 rounded-full bg-slate-900 animate-bounce delay-200"></span>
                    <span className="text-[11px] text-slate-500">Retrieving local indices...</span>
                  </div>
                )}

                {chatError && (
                  <div className="p-3 bg-red-50 text-red-800 border border-red-200 text-xs rounded-lg flex items-center gap-2">
                    <AlertCircle className="w-4 h-4 text-red-600 flex-shrink-0" />
                    <span>{chatError}</span>
                  </div>
                )}
              </div>

              {/* Chat Input panel */}
              <form onSubmit={handleSendMessage} className="p-3 border-t border-slate-200 bg-slate-50 flex gap-2">
                <input 
                  type="text"
                  value={chatInput}
                  onChange={(e) => setChatInput(e.target.value)}
                  placeholder="Ask me anything (e.g. What qualifications does MTN look for in data graduates?)"
                  className="flex-1 text-xs p-2.5 bg-white border border-slate-300 rounded-md focus:border-slate-900 outline-none"
                />
                <button
                  type="submit"
                  disabled={isChatting || !chatInput.trim()}
                  className="bg-slate-950 text-white px-4 py-2 rounded-md hover:bg-slate-800 transition-colors flex items-center justify-center cursor-pointer disabled:opacity-40"
                >
                  <Send className="w-4 h-4" />
                </button>
              </form>

            </div>

          </motion.div>
        )}

        {/* ============================================================== */}
        {/* TAB 4: MOCK RAG PIPELINE DEBUGGER WORKSPACE                    */}
        {/* ============================================================== */}
        {activeTab === "pipeline" && (
          <motion.div 
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="grid grid-cols-1 lg:grid-cols-5 gap-8"
          >
            
            {/* Control panel & Educational pipeline summary */}
            <div className="lg:col-span-2 space-y-6">
              
              <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
                <h3 className="font-bold text-slate-950 text-base border-b pb-3 mb-3 flex items-center gap-2">
                  <Layers className="w-5 h-5 text-indigo-600" />
                  RAG Pipeline Controller
                </h3>
                
                <p className="text-xs text-slate-650 leading-relaxed mb-4">
                  To achieve total data sovereignty and avoid third-party exposure, Gradion constructs local semantic indices. Students and deans can test the parsing mechanics of the crawler here!
                </p>

                <div className="space-y-4">
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1">
                      Simulate scraping keyword target
                    </label>
                    <input 
                      type="text"
                      value={simulatedPrompt}
                      onChange={(e) => setSimulatedPrompt(e.target.value)}
                      placeholder="e.g. Zeepay frontend UI engineer"
                      className="w-full text-xs p-2 bg-slate-50 border border-slate-200 rounded focus:border-slate-900 outline-none"
                    />
                  </div>

                  <button
                    onClick={runScrapingPipeline}
                    disabled={isScraping}
                    className="w-full py-2.5 bg-slate-950 text-white rounded text-xs font-bold hover:bg-slate-800 transition-colors flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50"
                  >
                    <Play className="w-3.5 h-3.5" />
                    {isScraping ? "Scraping & Formatting..." : "Trigger Scrape & Vectorize Process"}
                  </button>
                </div>
              </div>

              {/* RAG pipeline theory maps */}
              <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
                <h4 className="font-semibold text-slate-900 text-xs uppercase tracking-wider mb-3">
                  Under the Hood: Vector pipeline
                </h4>
                
                <div className="space-y-3 font-mono text-[11px] text-slate-700">
                  <div className="flex items-start gap-2.5">
                    <span className="w-5 h-5 rounded bg-slate-100 flex items-center justify-center text-[10px] font-bold text-slate-900">1</span>
                    <div>
                      <strong className="text-slate-900 block">Scrape & Clean</strong>
                      <span className="text-[10px] text-slate-500">Isolate HTML paragraphs, clean redundant characters, identify framework mentions.</span>
                    </div>
                  </div>

                  <div className="flex items-start gap-2.5">
                    <span className="w-5 h-5 rounded bg-slate-100 flex items-center justify-center text-[10px] font-bold text-slate-900">2</span>
                    <div>
                      <strong className="text-slate-900 block">Embeddings Matrix</strong>
                      <span className="text-[10px] text-slate-500">Sentence-Transformers map strings into dense float arrays matching semantical spaces.</span>
                    </div>
                  </div>

                  <div className="flex items-start gap-2.5">
                    <span className="w-5 h-5 rounded bg-slate-100 flex items-center justify-center text-[10px] font-bold text-slate-900">3</span>
                    <div>
                      <strong className="text-slate-900 block">Vector Storage</strong>
                      <span className="text-[10px] text-slate-500">Index dense floats into localized storage. Query items with Cosine Similarity algorithms.</span>
                    </div>
                  </div>
                </div>

              </div>
            </div>

            {/* Sandbox screen log terminal */}
            <div className="lg:col-span-3 space-y-6">
              
              <div className="bg-[#0f172a] text-slate-300 border border-slate-850 rounded-xl p-5 shadow-sm font-mono text-xs flex flex-col h-[460px] justify-between">
                <div>
                  <div className="flex justify-between items-center border-b border-slate-850 pb-2 mb-3">
                    <div className="flex items-center gap-1.5">
                      <Terminal className="w-4 h-4 text-slate-500" />
                      <span className="text-slate-400">Gradion-Crawler-Console: ~ bash-script</span>
                    </div>
                    <span className="text-[10px] uppercase font-bold text-indigo-400">Pipeline Status</span>
                  </div>

                  {/* Dynamic scraper state indicator */}
                  <div className="flex gap-4 items-center mb-4 bg-slate-950 p-3 rounded-lg border border-slate-850">
                    <div className="flex-1 space-y-1">
                      <div className="text-[10px] text-slate-500">PROCESSING GRID LAYER</div>
                      <div className="text-white font-bold flex items-center gap-2">
                        {isScraping ? (
                          <>
                            <RefreshCw className="w-3.5 h-3.5 animate-spin text-indigo-400" />
                            Active Stream Processing
                          </>
                        ) : scrapeStep === 5 ? (
                          <>
                            <span className="w-2 h-2 rounded bg-emerald-400 block"></span>
                            Index Committed to DB
                          </>
                        ) : (
                          "Idle. Awaiting execution trigger."
                        )}
                      </div>
                    </div>
                    
                    <div className="grid grid-cols-4 gap-1 flex-shrink-0">
                      <span className={cn("w-3 h-3 rounded", scrapeStep >= 1 ? "bg-indigo-500" : "bg-slate-800")}></span>
                      <span className={cn("w-3 h-3 rounded", scrapeStep >= 2 ? "bg-indigo-500" : "bg-slate-800")}></span>
                      <span className={cn("w-3 h-3 rounded", scrapeStep >= 3 ? "bg-indigo-500" : "bg-slate-800")}></span>
                      <span className={cn("w-3 h-3 rounded", scrapeStep >= 4 ? "bg-emerald-500" : "bg-slate-800")}></span>
                    </div>
                  </div>

                  {/* Scraped text logs list */}
                  <div className="space-y-1 max-h-[220px] overflow-y-auto bg-slate-950 p-3 rounded border border-slate-850/60 font-mono text-[10px] text-teal-400">
                    {scrapedLogs.length === 0 ? (
                      <span className="text-slate-500 italic block">Ready to inject live scraping payload. Push controller button above to trigger.</span>
                    ) : (
                      scrapedLogs.map((log, index) => (
                        <div key={index} className="flex gap-2">
                          <span className="text-slate-600">{index + 1}:</span>
                          <span>{log}</span>
                        </div>
                      ))
                    )}
                  </div>
                </div>

                {/* Scraped Job committed successfully output */}
                <div>
                  {scrapedJobResult && (
                    <motion.div 
                      initial={{ opacity: 0, scale: 0.98 }}
                      animate={{ opacity: 1, scale: 1 }}
                      className="p-3 bg-[#0d2a1b]/60 border border-emerald-900/60 rounded text-xs text-slate-350"
                    >
                      <span className="text-[9px] uppercase font-bold text-emerald-400 tracking-wider block">
                        CHROMA DB PERSISTED COMMITTED DIRECTIVES:
                      </span>
                      <div className="mt-1 flex justify-between">
                        <span>
                          <strong>{scrapedJobResult.company}</strong> - {scrapedJobResult.title}
                        </span>
                        <span className="text-emerald-400 font-bold">Matched Gaps Evaluated</span>
                      </div>
                      <div className="text-[10px] text-slate-500 mt-1">
                        Required skills: {scrapedJobResult.requiredSkills.join(", ")}
                      </div>
                    </motion.div>
                  )}
                  
                  <div className="text-[10px] text-slate-500 text-right mt-2 flex justify-between items-center font-mono">
                    <span>Gradion predictive talent cluster build matrix</span>
                    <span>Accra, 2026</span>
                  </div>
                </div>
              </div>

            </div>

          </motion.div>
        )}

      </main>
    </div>

    {/* Bottom Status Footer matching theme */}
    <footer className="h-8 bg-slate-100 border-t border-slate-200 px-6 flex items-center justify-between shrink-0 font-mono text-[10px] text-slate-500 z-50 select-none">
      <div className="flex items-center space-x-4 uppercase tracking-tighter/80">
        <span>Version: 2.0.4-STABLE</span>
        <span className="h-3 w-[1px] bg-slate-300"></span>
        <span>Node: local-instance-gh-01</span>
        <span className="h-3 w-[1px] bg-slate-300"></span>
        <span>DB: ChromaDB Vector Store</span>
      </div>
      <div className="hidden sm:block text-slate-405 font-medium">
        © 2026 Gradion • Bridging Ambition with West Africa&apos;s Tech Industry
      </div>
    </footer>

    </div>
  );
}
