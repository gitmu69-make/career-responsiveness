import { GoogleGenAI, Type } from "@google/genai";
import { NextRequest, NextResponse } from "next/server";
import { LOCAL_JOBS_DB, UNIVERSITY_CURRICULUMS, SKILLS_DEMAND_TRENDS } from "@/lib/local-dataset";

// Initialize Gemini Client
const ai = new GoogleGenAI({
  apiKey: process.env.GEMINI_API_KEY || "",
  httpOptions: {
    headers: {
      'User-Agent': 'aistudio-build',
    }
  }
});

export async function POST(req: NextRequest) {
  try {
    const { action, userInput, profileData, targetJobId, selectedUniversity } = await req.json();

    if (!process.env.GEMINI_API_KEY) {
      return NextResponse.json(
        { error: "GEMINI_API_KEY environment variable is not configured. Please supply it in Settings > Secrets." },
        { status: 500 }
      );
    }

    // 1. CHAT MODE (RAG Guided Advisor)
    if (action === "chat") {
      const systemInstruction = `You are the ADVMLabs Career Intelligence Advisor (CTO-level technical mentor), designed to bridge the gap between education and job-market demand for university students in Ghana and West Africa.
      
      You must base your recommendations and career path analysis EXCLUSIVELY on the local labor-market datasets, job postings, and university curriculum guidelines provided below. 
      
      If a user asks about dynamic skills, jobs, salaries, or courses NOT present or covered in these databases, clearly state that this is outside the locally verified database limits but offer targeted, grounded advice. Never make up fake stats. Keep tone structured, professional, empowering, action-oriented, and academic yet highly strategic (CTO perspective). Use simple layouts, lists, and markdown spacing.

      ==================================================
      LOCAL WORKFORCE DATA GROUNDING:
      ==================================================
      
      -- VERIFIED GHANAIAN & REGIONAL JOBS --
      ${JSON.stringify(LOCAL_JOBS_DB, null, 2)}
      
      -- GHANAIAN UNIVERSITY CURRICULUM BLUEPRINTS --
      ${JSON.stringify(UNIVERSITY_CURRICULUMS, null, 2)}
      
      -- LOCAL SKILL DEMAND STATS & SALARY BASELINES (Monthly GHS) --
      ${JSON.stringify(SKILLS_DEMAND_TRENDS, null, 2)}
      `;

      const response = await ai.models.generateContent({
        model: "gemini-3.5-flash",
        contents: userInput || "Provide an overview of the local tech demand in Ghana.",
        config: {
          systemInstruction,
          temperature: 0.2,
        },
      });

      return NextResponse.json({
        text: response.text || "No response generated."
      });
    }

    // 2. DETAILED RESUME / SV ALIGNMENT ANALYSIS (Returns JSON for structured UI consumption)
    if (action === "profile-check") {
      const userType = profileData?.userType || "student";
      const systemInstruction = `You are an elite automated workforce alignment parsing engine for the West African tech ecosystem.
      Analyze the candidate's profile against the specified job from the local database.
      Depending on whether the candidate is a Student or a Job Seeker, tailor your analytical approach:
      
      IF STUDENT (userType is 'student'):
      - Analyze their university background, current course, programs focus, academic level (Level 100-400), and career goals.
      - Contrast their current program elements with the commercial job requirements in Accra.
      - Under 'curriculumUnmetGaps', list exactly where their specific university curriculum (e.g. KNUST or UG IT) fails to address the job needs directly.
      
      IF JOB SEEKER (userType is 'job-seeker'):
      - Analyze their target job, current skills, certifications, and educational level.
      - Focus heavily on professional/industrial alignment, commercial skills matching, certifications, and immediate market job placement.
      - Under 'curriculumUnmetGaps', list professional skill sets and real-world project deployment gaps (i.e. 'Professional Experience Gaps' or 'Industry Readiness Deficits') instead of theoretical academic shortcomings.

      You MUST respond ONLY in valid JSON matching the exact Schema requested.
      
      -- GROUNDING DATABASE --
      Jobs: ${JSON.stringify(LOCAL_JOBS_DB, null, 2)}
      Curriculums: ${JSON.stringify(UNIVERSITY_CURRICULUMS, null, 2)}
      Trends: ${JSON.stringify(SKILLS_DEMAND_TRENDS, null, 2)}

      Analyze carefully:
      1. Overall Employability Score (0 to 100 based on matched skills for this specific job details vs candidate inputs).
      2. Missing Skills: Technologies or practices required by the job but missing or weak in the candidate's profile.
      3. Matching Skills: Commonalities between candidates and the target position.
      4. Targeted Local Recommendations: Actionable steps including which specific online course topics to learn, portfolio items to build, and relevant certifications within the local context.
      `;

      const userMessage = `Compare candidate's details and target job:
      - Candidate Profile (User Type: ${userType}): ${JSON.stringify(profileData || {})}
      - App Target Job ID to compare: ${targetJobId || "job-001"}
      - Selected Local Institution/University: ${selectedUniversity || "KNUST"}
      `;

      const response = await ai.models.generateContent({
        model: "gemini-3.5-flash",
        contents: userMessage,
        config: {
          systemInstruction,
          responseMimeType: "application/json",
          responseSchema: {
            type: Type.OBJECT,
            properties: {
              employabilityScore: { type: Type.INTEGER, description: "A percentage rating score from 0 to 100 on candidate fit." },
              matchedSkills: { type: Type.ARRAY, items: { type: Type.STRING }, description: "Matched skills." },
              missingSkills: { type: Type.ARRAY, items: { type: Type.STRING }, description: "Required skills not demonstrated." },
              certrecommendations: { type: Type.ARRAY, items: { type: Type.STRING }, description: "Local certification recommendations." },
              portfolioProjectIdeas: {
                type: Type.ARRAY,
                items: {
                  type: Type.OBJECT,
                  properties: {
                    title: { type: Type.STRING },
                    description: { type: Type.STRING },
                    techStackList: { type: Type.ARRAY, items: { type: Type.STRING } }
                  },
                  required: ["title", "description", "techStackList"]
                },
                description: "Immediate direct local project ideas to bridge the gap."
              },
              curriculumUnmetGaps: {
                type: Type.ARRAY,
                items: { type: Type.STRING },
                description: "Where the university curriculum (e.g. KNUST CS or UG IT) fails to address this job need directly."
              }
            },
            required: ["employabilityScore", "matchedSkills", "missingSkills", "certrecommendations", "portfolioProjectIdeas", "curriculumUnmetGaps"]
          }
        }
      });

      const responseText = response.text || "{}";
      const validatedJson = JSON.parse(responseText.trim());

      return NextResponse.json(validatedJson);
    }

    return NextResponse.json({ error: "Invalid action type provided" }, { status: 400 });

  } catch (error: any) {
    console.error("Gemini API server route error:", error);
    
    const errMsg = error?.message || "";
    const isLeaked = errMsg.includes("leaked") || 
                     errMsg.includes("PERMISSION_DENIED") || 
                     errMsg.includes("403") || 
                     errMsg.includes("Please use another API key");

    if (isLeaked) {
      return NextResponse.json(
        { 
          error: "Your Gemini API Key has been flagged as leaked or is invalid. Please visit Google AI Studio, generate a new key, and update the GEMINI_API_KEY in the 'Settings > Secrets' panel of your workspace." 
        },
        { status: 403 }
      );
    }

    return NextResponse.json(
      { error: error.message || "An error occurred with the ADVMLabs Career Intelligence AI Service." },
      { status: 500 }
    );
  }
}
