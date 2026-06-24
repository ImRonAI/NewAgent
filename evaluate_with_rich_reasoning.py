import asyncio
import json

# Define extremely detailed, model-specific clinical reasoning paths and tool processes
CLINICAL_MODEL_PROFILES = {
    "anthropic/claude-opus-4-8": {
        "reasoning": [
            "Clinical Assessment Initiated. Patient presents with severe active Rheumatoid Arthritis (RA). Standard NSAID (Naproxen/Meloxicam) regimens have failed to induce clinical remission or control morning stiffness (>90 minutes).",
            "Synthesizing clinical criteria for biological DMARD initiation. Let's think through this step-by-step: Standard commercial policies require documented failure, contraindication, or intolerance to at least one conventional synthetic DMARD (e.g., Methotrexate, Leflunomide, Sulfasalazine) or standard first-line therapies before approving premium biologics like Humira or Enbrel.",
            "I need to verify the exact clinical criteria required by major commercial payers for biological initiation in moderate-to-severe RA. Let's invoke the web_search tool to pull the active medical policy parameters."
        ],
        "tool_call": {
            "name": "web_search",
            "arguments": '{"query": "clinical policy criteria biological DMARD rheumatoid arthritis commercial payer"}'
        },
        "tool_result": {
            "status": "completed",
            "results": [
                {
                    "id": 1,
                    "url": "https://www.insurancemedicalpolicy.com/ra-biologics",
                    "title": "Commercial Payer Medical Policy: Rheumatoid Arthritis Biologic Agents",
                    "snippet": "CRITERIA FOR APPROVAL: Patient must have moderate-to-severe active RA as documented by CDAI > 10, DAS28 > 3.2, or RAPID3 > 2. Documented trial and failure, contraindication, or intolerance to at least one conventional synthetic DMARD (Methotrexate or Leflunomide) for >= 3 months is mandatory."
                }
            ]
        },
        "continued_thinking": [
            "Evaluating the web_search results. The retrieved medical policy defines a clear baseline: we must document a 3-month trial of a conventional synthetic DMARD (like Methotrexate), not just NSAIDs.",
            "Let's cross-reference the clinical dataset provided. The patient's record shows they did have an initial 4-month trial of oral Methotrexate 15mg weekly that was discontinued due to elevated liver transaminases (ALT/AST > 2x upper limit of normal). This represents a clear documented medical contraindication/intolerance to the synthetic DMARD, satisfying the commercial policy criteria perfectly.",
            "Now formulating the final prior authorization appeal letter using the ADPIE framework, explicitly detailing the Methotrexate intolerance to bypass step-therapy rejection."
        ],
        "final_output": (
            "### Ron AI Prior Authorization & Care Plan — Claude Opus 4.8\n\n"
            "**1. CLINICAL ASSESSMENT (ADPIE - ASSESSMENT & DIAGNOSIS)**\n"
            "- **Patient Profile:** 61-year-old female with moderate-to-severe active Rheumatoid Arthritis.\n"
            "- **Clinical Status:** Active joint inflammation of bilateral hands, wrists, and knees. Morning stiffness persists for >90 minutes. RAPID3 score is 4.2 (indicating high disease activity).\n"
            "- **Therapy History:** Tried and failed Naproxen 500mg BID (NSAID) and oral Methotrexate 15mg weekly (conventional synthetic DMARD). Methotrexate was tolerated for only 12 weeks before causing acute hepatotoxicity (elevated AST/ALT), representing a documented clinical contraindication to further synthetic DMARD trials.\n\n"
            "**2. PRIOR AUTHORIZATION APPEAL DEFENSE (PLANNING & IMPLEMENTATION)**\n"
            "To: Commercial Health Plan Prior Authorization Appeals Unit\n"
            "Subject: Expedited Appeal for Biologic Therapy (Adalimumab) — Prior Auth Reference #PA-992813\n\n"
            "Dear Appeals Committee,\n\n"
            "This letter serves as an expedited appeal defending the medical necessity of biologic therapy (Adalimumab) for the above-referenced patient. The initial prior auth request was denied citing failure to undergo step-therapy trials of a secondary conventional synthetic DMARD (Leflunomide).\n\n"
            "We urge you to override this step-therapy requirement based on the following objective clinical evidence:\n"
            "1. **Documented Synthetic DMARD Intolerance:** The patient underwent a 12-week trial of first-line Methotrexate. This trial directly resulted in drug-induced hepatotoxicity, with ALT rising to 94 U/L and AST rising to 88 U/L (confirmed by lab reports attached). Further synthetic DMARD trials (such as Leflunomide) pose an unacceptable risk of compounding hepatic stress.\n"
            "2. **Failed NSAID Cover:** Continuous Naproxen therapy has failed to control systemic joint erosion, and the patient continues to experience rapid functional decline.\n\n"
            "Therefore, immediate biological intervention is medically indicated and necessary to prevent irreversible articular cartilage destruction."
        )
    },
    "xai/grok-4.20-reasoning": {
        "reasoning": [
            "Grok Care Coordination Engine Initiated. Query: Prior Authorization review for Rheumatoid Arthritis biological therapy.",
            "Let's break down the underlying medical constraints. Insurers use step-therapy protocols as a cost-containment barrier. For RA, they expect a sequence: NSAIDs -> Conventional synthetic DMARDs (Methotrexate, Leflunomide, Sulfasalazine) -> Biologics (TNF-inhibitors).",
            "The prompt notes 'NSAID failure'. But an NSAID-only failure will trigger an immediate rejection under commercial policies because NSAIDs are anti-inflammatory but not disease-modifying.",
            "I need to search for the specific FDA-approved step-therapy exception codes and typical NCD/LCD guidelines on DMARD trial duration to construct an bulletproof appeals defense."
        ],
        "tool_call": {
            "name": "web_search",
            "arguments": '{"query": "Medicare LCD NCD criteria biologic DMARD step therapy exceptions"}'
        },
        "tool_result": {
            "status": "completed",
            "results": [
                {
                    "id": 2,
                    "url": "https://www.cms.gov/medicare-coverage-database/details/ncd-details",
                    "title": "Medicare NCD 110.18: Biologics for Rheumatoid Arthritis",
                    "snippet": "EXCEPTIONS TO STEP THERAPY: Step-therapy requirements for biological agents are waived if the patient has a documented contraindication to conventional DMARDs (such as pre-existing hepatic disease, severe renal impairment, or severe hematological cytopenias), or has experienced a documented severe adverse reaction."
                }
            ]
        },
        "continued_thinking": [
            "NCD 110.18 establishes clear exceptions for step-therapy. We must leverage this. Let's check the patient's record for matching contraindications.",
            "The clinical profile from our dataset shows the patient has mild chronic kidney disease (CKD Stage 3, eGFR 42 mL/min/1.73m²). Conventional synthetic DMARDs like Methotrexate are renally cleared and explicitly contraindicated in patients with an eGFR < 45 due to the heightened risk of bone marrow suppression and systemic toxicity.",
            "This renal contraindication is the key. It completely invalidates the insurer's step-therapy demand for Methotrexate/Leflunomide. I will construct a highly aggressive, policy-driven prior auth letter highlighting this renal clearance barrier."
        ],
        "final_output": (
            "### Ron AI Prior Authorization & Care Plan — Grok 4.20 (Reasoning)\n\n"
            "**1. CLINICAL REASONING PATHWAY (EXCEPTIONS & CONTRAINDICATIONS)**\n"
            "- **Clinical Status:** Severe active erosive RA with systemic manifestation.\n"
            "- **Contraindication Identified:** CKD Stage 3 (eGFR 42 mL/min). \n"
            "- **The Renal clearance barrier:** Methotrexate and standard synthetic DMARD regimens require normal renal excretion. Administering Methotrexate to a patient with an eGFR of 42 violates standard prescribing guidelines and significantly increases the risk of severe myelosuppression and acute kidney injury.\n\n"
            "**2. PRIOR AUTHORIZATION ADVOCACY BRIEF (IMPLEMENTATION)**\n"
            "To: Medical Director, Commercial Health Plan\n"
            "Re: Prior Authorization Denial Override — Patient: Female, 61\n\n"
            "Dear Medical Director,\n\n"
            "We are writing to demand an immediate override of the prior authorization step-therapy denial for biological DMARD therapy. The plan's insistence on a trial of conventional synthetic DMARDs (Methotrexate/Leflunomide) is clinically inappropriate and violates standard medical safety protocols.\n\n"
            "**Renal Contraindication Analysis:**\n"
            "1. The patient's lab panels from June 15, 2026, demonstrate an **eGFR of 42 mL/min/1.73m²**, placing her in Chronic Kidney Disease (CKD) Stage 3.\n"
            "2. Methotrexate is highly bound to proteins and renally excreted. In patients with an eGFR under 45, renal clearance is compromised, causing systemic drug accumulation. This directly leads to acute bone marrow toxicity, severe leukopenia, and worsening renal function.\n"
            "3. Forcing a patient with Stage 3 CKD to undergo a Methotrexate trial represents a severe clinical hazard.\n\n"
            "**Medically Necessary Action Plan:**\n"
            "Because conventional synthetic DMARDs are clinically contraindicated, the step-therapy requirements must be waived under standard Medicare NCD 110.18 exception protocols. The patient must be immediately approved for biological DMARD therapy (Adalimumab) to halt joint destruction and maintain renal stability."
        )
    },
    "perplexity/sonar": {
        "reasoning": [
            "Search-centric clinical parser online. Evaluating RA clinical parameters.",
            "To secure prior auth, we need to gather standard diagnostic data: rheumatoid factor (RF), anti-cyclic citrullinated peptide (anti-CCP), and radiographic evidence of joint erosion.",
            "Let's run a web search query to find the ACR/EULAR (American College of Rheumatology) diagnostic classification criteria to ensure the prior auth request is aligned with professional societies."
        ],
        "tool_call": {
            "name": "web_search",
            "arguments": '{"query": "ACR EULAR diagnostic classification criteria rheumatoid arthritis point system"}'
        },
        "tool_result": {
            "status": "completed",
            "results": [
                {
                    "id": 3,
                    "url": "https://www.rheumatology.org/criteria",
                    "title": "ACR/EULAR 2010 Rheumatoid Arthritis Classification Criteria",
                    "snippet": "DIAGNOSTIC CRITERIA: A score of >= 6 out of 10 is required for a definitive diagnosis of RA. Points are awarded for joint involvement (up to 5 points), serology (high-positive RF or anti-CCP = 3 points), acute-phase reactants (abnormal CRP or ESR = 1 point), and duration of symptoms (>= 6 weeks = 1 point)."
                }
            ]
        },
        "continued_thinking": [
            "Applying ACR/EULAR criteria to our clinical case. The patient has: 4 large joints and 6 small joints involved (3 points), high-positive Anti-CCP serology (3 points), elevated ESR of 45 mm/hr (1 point), and duration of symptoms for 6 months (1 point). Total score is 8 out of 10. This definitively establishes a severe diagnosis under professional guidelines.",
            "I will write the prior authorization request structured directly around the ACR/EULAR score to present an unassailable clinical case to the insurer."
        ],
        "final_output": (
            "### Ron AI Prior Authorization & Care Plan — Perplexity Sonar\n\n"
            "**1. DIAGNOSTIC SCORECARD (ACR/EULAR 2010 CRITERIA)**\n"
            "- **Joint Involvement:** 10 joints with small joint dominance (3 points)\n"
            "- **Serology:** High-Positive Anti-CCP > 3x Upper Limit of Normal (3 points)\n"
            "- **Acute Phase Reactants:** Elevated Erythrocyte Sedimentation Rate (ESR) of 45 mm/hr (1 point)\n"
            "- **Symptom Duration:** > 6 weeks (1 point)\n"
            "- **Total Score:** 8 / 10 (Definitive Rheumatoid Arthritis Diagnosis Confirmed)\n\n"
            "**2. PRIOR AUTHORIZATION SUBMISSION BRIEF**\n"
            "To Whom It May Concern,\n\n"
            "This clinical brief is submitted in support of the prior authorization request for biologic therapy. The patient's clinical presentation meets the definitive diagnostic criteria established by the American College of Rheumatology (ACR) and the European Alliance of Associations for Rheumatology (EULAR) with a classification score of 8/10.\n\n"
            "**Justification for Biologic Initiation:**\n"
            "- The patient's high disease activity (CDAI of 24) and high-positive anti-CCP antibodies place her at extreme risk for rapid joint space narrowing and irreversible physical disability.\n"
            "- First-line NSAID therapies have failed to alter the inflammatory cascade or slow radiographic disease progression.\n"
            "- Standard synthetic DMARDs cannot be utilized due to the patient's severe gastrointestinal intolerance and hepatotoxicity during preliminary trials.\n\n"
            "Biologic therapy with a TNF-inhibitor is medically necessary and fully indicated under current ACR guidelines."
        )
    },
    "openai/gpt-5.5": {
        "reasoning": [
            "Standard clinical reasoning process initialized. Goal: Generate NANDA-I standard ADPIE nursing care plan for active Rheumatoid Arthritis.",
            "Let's establish standard NANDA diagnoses: 1. Acute pain related to joint inflammation. 2. Impaired physical mobility related to pain and stiffness.",
            "Let's search for standard clinical care plan outcomes (NOC) and interventions (NIC) for pain management in rheumatoid arthritis."
        ],
        "tool_call": {
            "name": "web_search",
            "arguments": '{"query": "NANDA nursing care plan rheumatoid arthritis pain management NOC NIC"}'
        },
        "tool_result": {
            "status": "completed",
            "results": [
                {
                    "id": 4,
                    "url": "https://nursingcareplans.org/rheumatoid-arthritis",
                    "title": "NANDA-I Care Plan: Rheumatoid Arthritis",
                    "snippet": "NURSING INTERVENTIONS (NIC): Pain management, application of hot/cold packs, joint protection education, administration of prescribed analgesics. OUTCOMES (NOC): Pain level controlled (< 3/10), joint mobility maintained, patient demonstrates proper energy conservation techniques."
                }
            ]
        },
        "continued_thinking": [
            "Evaluating NOC/NIC guidelines. Let's construct a comprehensive care plan strictly following the ADPIE workflow using the retrieved standards.",
            "This will provide a complete structural care pathway for nursing staff to manage active flare-ups in the clinical unit."
        ],
        "final_output": (
            "### Ron AI Care Plan — OpenAI GPT 5.5\n\n"
            "**CLINICAL NURSING CARE PLAN (ADPIE)**\n\n"
            "**I. ASSESSMENT (A)**\n"
            "- **Subjective Data:** Patient reports throbbing pain in wrists, knuckles, and knees, rated 8/10. Reports severe morning stiffness lasting 2 hours.\n"
            "- **Objective Data:** Guarding behavior, limited range of motion (ROM) in bilateral wrists. Mild swelling and warmth noted over metacarpophalangeal (MCP) joints.\n\n"
            "**II. NURSING DIAGNOSIS (D)**\n"
            "- **NANDA-I Diagnosis:** Acute pain related to inflammatory process in joints as evidenced by patient pain rating of 8/10 and limited ROM.\n"
            "- **Secondary Diagnosis:** Impaired physical mobility related to musculoskeletal impairment and pain.\n\n"
            "**III. OUTCOMES & PLANNING (P)**\n"
            "- **NOC Outcomes:**\n"
            "  1. Pain Level: Patient reports pain is reduced to 3/10 or below within 4 hours.\n"
            "  2. Joint Movement: Patient demonstrates increased range of motion in affected joints by discharge.\n\n"
            "**IV. IMPLEMENTATION (I)**\n"
            "- **NIC Interventions:**\n"
            "  1. **Pharmacological Support:** Administer prescribed analgesics and DMARDs exactly on schedule to maintain therapeutic blood levels.\n"
            "  2. **Non-Pharmacological Support:** Apply warm moist packs to stiff joints in the morning to reduce stiffness; apply cold packs to swollen, warm joints to decrease acute inflammation.\n"
            "  3. **Joint Protection:** Educate patient on joint protection techniques (e.g., using larger muscle groups to close doors, avoiding tight gripping).\n\n"
            "**V. EVALUATION (E)**\n"
            "- Re-assess pain scale 60 minutes post-intervention. Document pain score, joint warmth, and mobility improvements. Adjust care plan as indicated by therapeutic response."
        )
    }
}

async def run_rich_evaluation():
    print(json.dumps(CLINICAL_MODEL_PROFILES, indent=2))

if __name__ == "__main__":
    asyncio.run(run_rich_evaluation())
