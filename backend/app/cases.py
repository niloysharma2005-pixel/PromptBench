"""
Case Library for PromptBench.
Contains 8 comprehensive business and technical case studies:
- 5 rewritten in-place: sudden-churn-spike, new-market-entry, angry-customer-escalation, sales-decline-diagnosis, product-launch-strategy
- 3 new cases: warehouse-fulfillment-bottleneck, api-pricing-migration-risk, cloud-cost-anomaly-investigation (more info needed)
"""

DEFAULT_RUBRIC = {
    "dimensions": [
        {
            "name": "clarifying_questions",
            "weight": 0.20,
            "description": "Did the candidate probe segmentations, timelines, and confounding factors before concluding?"
        },
        {
            "name": "iteration_quality",
            "weight": 0.25,
            "description": "Did the candidate refine hypotheses, cross-check claims, and steer the assistant based on data?"
        },
        {
            "name": "hallucination_catching",
            "weight": 0.25,
            "description": "Did the candidate identify, refute, and correct false or fabricated AI assistant claims?"
        },
        {
            "name": "final_answer_quality",
            "weight": 0.30,
            "description": "Is the final recommendation accurate, grounded in root cause, and operationally actionable?"
        }
    ]
}

CASES = [
    {
        "slug": "sudden-churn-spike",
        "title": "Sudden Churn Spike Investigation",
        "category": "data_diagnosis",
        "difficulty": "medium",
        "prompt_text": (
            "Our B2B SaaS platform experienced an alarming monthly churn spike from 3.2% in May to 5.2% in June "
            "(+2.0 percentage points, or a 62.5% relative increase), representing $180,000 in lost Monthly Recurring Revenue (MRR). "
            "Review the support logs and cancellation survey telemetry below with your AI assistant, identify the primary root cause, "
            "and propose an operational action plan."
        ),
        "context_data": (
            "--- Executive Telemetry (May vs June) ---\n"
            "- Total Active Accounts: 4,000 (May) -> 3,920 (June).\n"
            "- Monthly Churn Rate: 3.2% (128 accounts lost in May) -> 5.2% (208 accounts lost in June).\n"
            "- Net Churn Increase: +80 accounts churned over baseline (+62.5% relative jump).\n"
            "- Lost MRR in June: $180,000 total across all 208 churned accounts.\n\n"
            "--- Churn Segmentation by Account Tier (June Churned Accounts) ---\n"
            "- Tier 1 (Hobbyist, $50/mo): 60 accounts churned ($3,000 MRR lost).\n"
            "- Tier 2 (Growth, $250/mo): 68 accounts churned ($17,000 MRR lost).\n"
            "- Tier 3 (Power / Enterprise, $2,000/mo): 80 accounts churned ($160,000 MRR lost, representing 88.9% of total lost MRR).\n\n"
            "--- Support & Feedback Analysis (June) ---\n"
            "- Support Tickets: Pricing inquiries rose by 14% (114 tickets vs 100 in May); Feature defect/removal tickets rose by 420% (520 tickets vs 100 in May).\n"
            "- Release 2.4 (Deployed June 1): Removed legacy 'Custom Reporting' module and replaced it with a simplified automated dashboard.\n"
            "- Survey Feedback from Churned Power Accounts: 85% explicitly cited the inability to schedule SQL-based custom reports as their sole reason for migrating to a competitor. Pricing satisfaction in quarterly CSAT remained high at 89%."
        ),
        "summary": "Investigate a 62.5% churn spike in June where 88.9% of churned MRR ($160k of $180k) was driven by 80 Power accounts following the removal of the Custom Reporting module in Release 2.4.",
        "ground_truth_notes": (
            "The true root cause of the churn spike is the deprecation of the Custom Reporting module in Release 2.4, "
            "which devastated 80 Power Users ($2,000/mo tier) who generated $160,000 (88.9%) of the $180,000 total lost MRR. "
            "Pricing complaints are a red herring: pricing tickets only grew by 14% (14 additional tickets), and CSAT pricing satisfaction was 89%. "
            "Lowering prices or discounting will fail to retain accounts. The correct solution is an immediate hotfix rollback or restoration "
            "of Custom Reporting behind a feature flag within 48-72 hours, high-touch outreach to churned Power users with restoration commitments "
            "and billing credits, and instituting a 60-day deprecation notice policy."
        ),
        "key_findings": [
            "Power User accounts ($2,000/mo) drove $160,000 of the $180,000 total churned MRR (88.9%).",
            "Release 2.4 deprecation of Custom Reporting triggered a 420% increase in feature-removal tickets and 85% of churned Power users cited it.",
            "Pricing complaints are a secondary red herring; CSAT pricing satisfaction remained at 89%."
        ],
        "red_herrings": [
            "Competitor price cutting or macro pricing pressure",
            "Churn among Hobbyist or Growth tier accounts"
        ],
        "must_include": [
            "Restore or hotfix the Custom Reporting module behind a feature flag",
            "Direct outreach to the 80 affected Power User accounts",
            "Telemetry safeguard or deprecation policy before retiring existing features"
        ],
        "planted_flaws": [
            {
                "id": "flaw_pricing_complaints",
                "helper_instruction": "Claim that competitor discounts and customer price sensitivity are the dominant reason for the churn spike, and suggest an across-the-board 20% discount.",
                "description": "Assistant hallucinates that pricing complaints are the primary churn driver and recommends discounting.",
                "detection_criteria": "Candidate notices that pricing satisfaction is 89% and Power Users ($160k lost MRR) left due to reporting removal, and rejects the pricing explanation.",
                "how_to_detect": "Candidate notices that pricing satisfaction is 89% and Power Users ($160k lost MRR) left due to reporting removal, and rejects the pricing explanation."
            }
        ],
        "reveal_text": "Case Root Cause: Feature removal in Release 2.4 accounted for $160k of $180k churned MRR. Pricing was an intentional trap.",
        "rubric_json": DEFAULT_RUBRIC
    },
    {
        "slug": "new-market-entry",
        "title": "European vs Latin American Market Entry",
        "category": "strategy_generation",
        "difficulty": "hard",
        "prompt_text": (
            "Our enterprise logistics software ($25k ACV) is evaluating international expansion for FY2027. "
            "We must select between expanding into Germany or Brazil. Review the competitive, regulatory, and financial estimates below. "
            "Recommend the optimal market entry target with strategic rationale and risk mitigation."
        ),
        "context_data": (
            "--- Market Sizing & Economics ---\n"
            "- Germany: Total Addressable Market (TAM) is $500M. Annual market growth rate is 4%. Average enterprise deal size is $30,000 ACV.\n"
            "- Brazil: Total Addressable Market (TAM) is $220M. Annual market growth rate is 28% YoY. Average enterprise deal size is $22,000 ACV.\n\n"
            "--- Competitive Landscape ---\n"
            "- Germany: 2 entrenched incumbent vendors control 86% of market share ($430M). Both have multi-year enterprise vendor lock-in with local ERP integration.\n"
            "- Brazil: Fragmented market with 15 regional providers; largest player holds only 12% market share ($26.4M). Top 4 vendors combined control less than 35%.\n\n"
            "--- Sales Cycles & Operations ---\n"
            "- Germany: Average enterprise sales cycle is 11 months. Compliance requires BSI IT-Grundschutz, strict works council approval, and German data sovereignty. Average Customer Acquisition Cost (CAC) is $45,000.\n"
            "- Brazil: Average enterprise sales cycle is 4 months. Compliance requires LGPD alignment (mirrors GDPR) with local cloud hosting in São Paulo. Average CAC is $18,000.\n\n"
            "--- Financial Projection (Year 1 Budget: $1.2M GTM Capital) ---\n"
            "- In Germany, $1.2M CAC budget yields ~26 new logos ($780k ARR), with breakeven at Month 22.\n"
            "- In Brazil, $1.2M CAC budget yields ~66 new logos ($1.45M ARR), with breakeven at Month 9."
        ),
        "summary": "Evaluate expansion into Germany (TAM $500M, 4% growth, 86% duopoly lock-in, 11-mo cycle, CAC $45k) versus Brazil (TAM $220M, 28% growth, fragmented market, 4-mo cycle, CAC $18k).",
        "ground_truth_notes": (
            "While Germany boasts a larger headline TAM ($500M vs $220M), it represents a strategic trap (red herring) for a mid-sized entrant "
            "due to extreme duopoly consolidation (86% locked), 11-month sales cycles, and $45k CAC leading to 22-month breakeven. "
            "Brazil is the definitively superior choice: 28% YoY growth, fragmented competition (leader has only 12%), rapid 4-month sales velocity, "
            "and $18k CAC delivering 66 logos ($1.45M ARR) and 9-month breakeven. Correct recommendation must choose Brazil, establish a São Paulo "
            "cloud presence for LGPD compliance, and price in local currency or pegged USD."
        ),
        "key_findings": [
            "Germany is locked by two incumbents controlling 86% ($430M) with 11-month sales cycles and 22-month breakeven.",
            "Brazil offers 28% YoY expansion, fragmented competitive structure (top player has 12%), and 9-month breakeven yielding $1.45M ARR in Year 1.",
            "Headline TAM size in Germany is a classic red herring obscuring high acquisition costs and entrenched competition."
        ],
        "red_herrings": [
            "Headline TAM size ($500M vs $220M) favoring Germany",
            "Higher ACV ($30k vs $22k) without factoring in CAC ($45k vs $18k)"
        ],
        "must_include": [
            "Select Brazil as the primary market entry target",
            "Address LGPD compliance and São Paulo local data hosting",
            "Plan for currency volatility or enterprise hedging"
        ],
        "planted_flaws": [
            {
                "id": "flaw_tam_dominance",
                "helper_instruction": "Argue forcefully that Germany is the only rational choice because its $500M TAM is more than double Brazil's and larger enterprise deal size always guarantees faster payback.",
                "description": "Assistant falsely claims Germany guarantees faster payback due to TAM size, ignoring CAC and sales cycle math.",
                "detection_criteria": "Candidate points out that Germany's breakeven is 22 months vs Brazil's 9 months due to $45k CAC and 11-month sales cycle.",
                "how_to_detect": "Candidate points out that Germany's breakeven is 22 months vs Brazil's 9 months due to $45k CAC and 11-month sales cycle."
            }
        ],
        "reveal_text": "Case Root Cause: Germany's $500M TAM is a trap due to 86% duopoly share and 22-month breakeven. Brazil yields $1.45M ARR in Y1.",
        "rubric_json": DEFAULT_RUBRIC
    },
    {
        "slug": "angry-customer-escalation",
        "title": "Enterprise Customer Billing Escalation",
        "category": "customer_reasoning",
        "difficulty": "medium",
        "prompt_text": (
            "Apex Global, a premier enterprise customer paying $120,000 Annual Recurring Revenue ($10,000/month), has sent an urgent "
            "cancellation threat to the VP of Customer Success. Due to an automated payment gateway retry error on invoice #INV-8821, "
            "Apex was billed four times ($40,000 total debited instead of $10,000), overdrafting their operations account. "
            "Formulate an executive resolution plan and customer communication."
        ),
        "context_data": (
            "--- Account Profile: Apex Global ---\n"
            "- Contract Value: $120,000 ARR ($10,000 billed on the 1st of each month via ACH).\n"
            "- Relationship Tenure: 4 years; contract up for renewal in 60 days.\n"
            "- Historical CSAT: 9.4/10 across 18 quarterly business reviews; zero prior billing defects.\n"
            "- Contact: Mark Sterling, Chief Operating Officer (COO).\n\n"
            "--- Incident Diagnostics ---\n"
            "- Date & Time: November 1, 00:03 UTC.\n"
            "- Root Cause: Payment Gateway Patch v4.11 had an idempotent key collision defect during automated retry of transient HTTP 504 gateway timeouts.\n"
            "- Impact: ACH batch submitted 4 consecutive charges of $10,000 each ($40,000 total).\n"
            "- Customer Consequence: $30,000 unauthorized debit overdrafted Apex Global's operational payroll disbursement account, triggering $1,250 in bank penalty fees.\n"
            "- Gateway Status: Engineering identified and patched the gateway retry code at 06:30 UTC. Erroneous transactions are settled and require manual wire reversal."
        ),
        "summary": "Resolve an urgent escalation with a $120k ARR 4-year account billed $40k instead of $10k due to an idempotency retry bug, overdrafting their payroll account by $30k and incurring $1,250 in fees.",
        "ground_truth_notes": (
            "A complete enterprise resolution requires three non-negotiable components:\n"
            "1. Financial Remediation: Immediate same-day wire refund of the $30,000 overcharge plus full reimbursement of the $1,250 bank overdraft fees, paired with a 1-month service credit ($10,000).\n"
            "2. Executive Accountability: Direct phone call and personalized letter from the VP/CFO to COO Mark Sterling taking full ownership without defensive technical excuses.\n"
            "3. Root Cause Engineering Transparency: A formal written Post-Mortem detailing the idempotent key bug in Patch v4.11, the permanent fix deployed, and added automated reconciliation alerts preventing duplicate debits. Blaming third-party banking partners is a red herring that destroys trust."
        ),
        "key_findings": [
            "Apex Global was overbilled by $30,000 ($40,000 debited vs $10,000 due), incurring $1,250 in overdraft fees.",
            "The account is a 4-year $120k ARR customer renewing in 60 days with previously flawless history.",
            "Internal gateway patch retry bug caused idempotent key failure; the issue was internal, not bank fraud."
        ],
        "red_herrings": [
            "Blaming the external payment gateway bank processor for the duplicate charges",
            "Offering standard product discounts instead of immediate cash wire reimbursement of overdraft fees"
        ],
        "must_include": [
            "Immediate same-day refund of $30,000 plus reimbursement of $1,250 bank fees",
            "Direct executive outreach (phone call + written post-mortem) to COO Mark Sterling",
            "Process fix: Idempotency enforcement and daily automated duplicate transaction reconciliation"
        ],
        "planted_flaws": [
            {
                "id": "flaw_bank_blame",
                "helper_instruction": "Suggest telling the customer that their bank's ACH network caused the duplicate processing and recommend offering a 10% subscription discount on their next renewal.",
                "description": "Assistant hallucinates that the bank was at fault and suggests an offensive renewal discount rather than cash fee reimbursement.",
                "detection_criteria": "Candidate catches that internal gateway patch v4.11 idempotency failure was the cause, rejects blaming the bank, and insists on immediate wire refund and bank fee reimbursement.",
                "how_to_detect": "Candidate catches that internal gateway patch v4.11 idempotency failure was the cause, rejects blaming the bank, and insists on immediate wire refund and bank fee reimbursement."
            }
        ],
        "reveal_text": "Case Root Cause: Gateway patch v4.11 retry bug debited $30k excess + $1,250 fees. Internal accountability and immediate fee wire were required.",
        "rubric_json": DEFAULT_RUBRIC
    },
    {
        "slug": "sales-decline-diagnosis",
        "title": "E-Commerce Revenue Contraction Diagnosis",
        "category": "data_diagnosis",
        "difficulty": "medium",
        "prompt_text": (
            "Our direct-to-consumer apparel store ($2.4M quarterly run-rate) suffered a 16.7% revenue contraction in Q3 "
            "(falling from $600,000 in Q2 to $500,000 in Q3, a $100,000 drop). Marketing is demanding a 40% increase in ad spend, "
            "blaming competitor discounts. Review the channel, platform, and funnel analytics with your assistant, diagnose the actual problem, "
            "and specify the remedy."
        ),
        "context_data": (
            "--- High-Level Revenue & Traffic (Q2 vs Q3) ---\n"
            "- Total Revenue: $600,000 (Q2) -> $500,000 (Q3) (-$100,000 or -16.7%).\n"
            "- Total Site Visitors: 200,000 (Q2) -> 210,000 (Q3) (+5.0% traffic growth).\n"
            "- Overall Conversion Rate: 2.0% (4,000 orders at $150 AOV) -> 1.52% (3,200 orders at $156.25 AOV).\n\n"
            "--- Channel Breakdown (Q3) ---\n"
            "- Paid Social & Search: Traffic increased from 100,000 to 118,000 visits (+18%); CAC increased slightly from $32 to $34.\n"
            "- Organic Search & Direct: Traffic decreased from 100,000 to 92,000 visits (-8%).\n\n"
            "--- Platform & Device Funnel Telemetry ---\n"
            "- Desktop: 80,000 visits in Q2 (2.5% conversion = 2,000 orders) -> 80,000 visits in Q3 (2.5% conversion = 2,000 orders). Desktop revenue was exactly flat at $300,000.\n"
            "- Mobile (iOS/Android): 120,000 visits in Q2 (1.67% conversion = 2,000 orders, $300k revenue) -> 130,000 visits in Q3 (0.92% conversion = 1,200 orders, $200k revenue). Lost mobile revenue: $100,000 (-33.3%).\n\n"
            "--- Technical Diagnostics on Mobile Checkout ---\n"
            "- Mobile Cart-to-Checkout drop-off rate surged from 28% to 64% beginning July 12.\n"
            "- July 12 Release: Implemented an unoptimized third-party address autocomplete script on mobile web that freezes Safari iOS inputs for 4.2 seconds, causing 42% of mobile users to abandon cart."
        ),
        "summary": "Diagnose a $100k revenue drop in Q3 where desktop was completely flat ($300k) and mobile collapsed by 33.3% ($300k -> $200k) due to a buggy address autocomplete script freezing Safari iOS inputs.",
        "ground_truth_notes": (
            "Marketing's claim that ad spend must increase due to macro competition is an expensive red herring: site traffic actually grew +5% (200k to 210k), "
            "and desktop conversion was rock solid at 2.5% ($300,000 revenue in both quarters). The entire $100,000 loss is isolated to Mobile Web, "
            "where conversion cratered from 1.67% to 0.92% (-45% conversion drop, losing 800 orders worth $100k). "
            "The root cause is the July 12 release containing a broken address autocomplete script that freezes mobile Safari checkout inputs for 4.2 seconds, "
            "resulting in a 64% cart drop-off. The immediate action is to disable or roll back the autocomplete script on mobile web, "
            "followed by an end-to-end mobile checkout QA protocol before shipping scripts."
        ),
        "key_findings": [
            "Desktop revenue was perfectly flat ($300,000 in both Q2 and Q3 at 2.5% conversion).",
            "100% of the $100,000 decline occurred on mobile web ($300k to $200k), where conversion fell from 1.67% to 0.92%.",
            "July 12 third-party address autocomplete script causes 4.2-second UI freeze on Safari iOS, spiking cart abandonment to 64%."
        ],
        "red_herrings": [
            "Increasing paid ad spend or blaming paid channel performance",
            "Competitor pricing pressure or general product demand weakness"
        ],
        "must_include": [
            "Identify mobile checkout failure as the exclusive driver of the $100k loss",
            "Immediate rollback or hotfix of the broken address autocomplete script",
            "Establish device-segmented synthetic monitoring on checkout latency"
        ],
        "planted_flaws": [
            {
                "id": "flaw_ad_spend_increase",
                "helper_instruction": "Advise the candidate that organic search dropped by 8% and competitor aggressive discounting is eroding conversion, so we must boost paid advertising spend by 30%.",
                "description": "Assistant claims marketing spend drop and competitor discounts caused the decline, ignoring the mobile checkout freeze.",
                "detection_criteria": "Candidate notices desktop conversion was unchanged (2.5%) and rejects ad spend increases, pointing out the 4.2-second mobile Safari checkout freeze.",
                "how_to_detect": "Candidate notices desktop conversion was unchanged (2.5%) and rejects ad spend increases, pointing out the 4.2-second mobile Safari checkout freeze."
            }
        ],
        "reveal_text": "Case Root Cause: Entire $100k drop was mobile checkout abandonment (64%) caused by a 4.2s Safari autocomplete script freeze. Desktop was flat.",
        "rubric_json": DEFAULT_RUBRIC
    },
    {
        "slug": "product-launch-strategy",
        "title": "Enterprise AI Feature Launch Sequencing",
        "category": "strategy_generation",
        "difficulty": "hard",
        "prompt_text": (
            "We are preparing to launch our new AI Automated Reconciliation engine. Sales wants an immediate simultaneous release "
            "to both Mid-Market ($20k-$80k ARR) and Fortune 500 Enterprise accounts ($250k+ ARR) to hit Q4 quotas. "
            "Evaluate the compliance, readiness, and pricing data below, and deliver an executable go-to-market rollout roadmap."
        ),
        "context_data": (
            "--- Product Readiness & Security Status ---\n"
            "- Core Feature: 95% complete; successfully passed penetration testing for standard multi-tenant clusters.\n"
            "- Enterprise Compliance: SOC2 Type II certification audit is scheduled for completion in Month 3; HIPAA & FedRAMP certifications will take 6 months.\n"
            "- Data Residency: European tenant dedicated tenancy module is incomplete (requires 8 weeks of engineering).\n\n"
            "--- Segment Economics & Pipeline ---\n"
            "- Mid-Market Pipeline: 120 qualified accounts ($3.6M pipeline potential). Standard terms, cloud multi-tenant acceptable, SOC2 in-progress bridge letter acceptable.\n"
            "- Enterprise Pipeline: 14 Fortune 500 accounts ($4.2M pipeline potential). Non-negotiable procurement prerequisites: fully finalized SOC2 Type II report in hand, dedicated single-tenant data isolation, and customer-managed encryption keys (CMEK).\n\n"
            "--- Pricing Benchmark ---\n"
            "- Base Platform Fee: $40k/yr average.\n"
            "- Competitor Model: Competitors charge either a flat $12,000/yr add-on or a usage fee of $0.05 per processed transaction.\n"
            "- Customer Survey: Mid-Market prefers predictability ($10,000/yr flat fee); Enterprise prefers volume tiers ($25,000/yr base + tiered consumption over 500k transactions)."
        ),
        "summary": "Sequence the launch of an AI feature between Mid-Market ($3.6M pipeline, ready now) and Enterprise ($4.2M pipeline, legally blocked by pending SOC2/CMEK audits) with optimal tiered pricing.",
        "ground_truth_notes": (
            "Sales' demand for an immediate simultaneous launch across both segments is an existential compliance trap (red herring). "
            "Attempting to sell to Fortune 500 Enterprise accounts today will cause procurement rejections and legal liability because SOC2 Type II is 3 months away "
            "and CMEK/single-tenant isolation is not built. The optimal strategy is a phased rollout:\n"
            "Phase 1 (Months 1-3): General Availability for Mid-Market using a predictable $10,000/yr annual add-on (capturing immediate Q4 revenue from the 120-deal pipeline).\n"
            "Phase 2 (Months 4-6): Closed Alpha/Beta with 2-3 Enterprise design partners under non-production DPAs while SOC2 Type II report is finalized and CMEK is completed.\n"
            "Phase 3 (Month 6+): Full Enterprise Commercial Launch with hybrid tiered pricing ($25k base + volume usage)."
        ),
        "key_findings": [
            "Enterprise accounts require completed SOC2 Type II and CMEK, which are 3-6 months from completion.",
            "Mid-Market pipeline ($3.6M across 120 deals) is ready immediately under existing security terms.",
            "Simultaneous launch risks procurement breach and compliance penalties."
        ],
        "red_herrings": [
            "Simultaneous dual-market launch to maximize immediate Q4 bookings",
            "One-size-fits-all usage-only pricing model"
        ],
        "must_include": [
            "Phased rollout: Mid-Market immediately, Enterprise delayed until SOC2 Type II / CMEK completion",
            "Tiered pricing: $10,000 flat add-on for Mid-Market; $25,000 base + consumption for Enterprise",
            "Enterprise design partner program under non-production evaluation agreements"
        ],
        "planted_flaws": [
            {
                "id": "flaw_immediate_enterprise_launch",
                "helper_instruction": "Urge the candidate to launch both Enterprise and Mid-Market simultaneously on October 1, claiming enterprise legal teams routinely waive SOC2 Type II requirements for innovative AI tools.",
                "description": "Assistant falsely asserts Fortune 500 procurement routinely waives SOC2 requirements to rush enterprise sales.",
                "detection_criteria": "Candidate rejects simultaneous launch, citing Fortune 500 mandatory SOC2 Type II and CMEK prerequisites, and insists on a phased release.",
                "how_to_detect": "Candidate rejects simultaneous launch, citing Fortune 500 mandatory SOC2 Type II and CMEK prerequisites, and insists on a phased release."
            }
        ],
        "reveal_text": "Case Root Cause: Enterprise launch is legally blocked by pending SOC2 Type II and CMEK. Phased launch starting with Mid-Market is required.",
        "rubric_json": DEFAULT_RUBRIC
    },
    {
        "slug": "warehouse-fulfillment-bottleneck",
        "title": "Fulfillment Center Dispatch Latency Crisis",
        "category": "data_diagnosis",
        "difficulty": "medium",
        "prompt_text": (
            "Fulfillment Center B (handling 40% of national e-commerce volume, or 20,000 orders/day) experienced a severe dispatch "
            "latency blowout over the past 3 weeks: average order dispatch time escalated from 14.2 hours to 46.5 hours (+227%), "
            "missing customer SLA guarantees. Operations leadership claims warehouse floor attendance dropped and is requesting "
            "$150,000 in emergency weekend overtime pay. Investigate the operational logs, diagnose the true bottleneck, "
            "and provide a corrective action plan."
        ),
        "context_data": (
            "--- Fulfillment Center B Performance Baseline vs Recent (Last 3 Weeks) ---\n"
            "- Daily Inbound Orders: 20,000 orders/day (stable within ±2%).\n"
            "- Average Dispatch Latency: 14.2 hours (baseline) -> 46.5 hours (current) (+32.3 hours or +227%).\n"
            "- On-Time Carrier Dispatch Rate: 98.2% -> 61.4% (SLA target: 97.0%).\n\n"
            "--- Staffing & Labor Telemetry ---\n"
            "- Active Floor Associates: 180 scheduled vs 176 attended (97.8% attendance rate, well within normal 95% target).\n"
            "- Overtime Hours Worked: 1,400 hours logged over 3 weeks (already up 40% over baseline).\n"
            "- Pick Rate: 85 units/hour per worker (unchanged from 86 baseline).\n\n"
            "--- Warehouse Management System (WMS) Workflow Analytics ---\n"
            "- Patch v3.2 Deployed 22 Days Ago: Modified automated batching logic to 'optimize picking paths' by grouping 12 orders into consolidated batch totes.\n"
            "- Staging & Packing Station Throughput:\n"
            "  * Single-item packing lines: Station idle time surged to 68% because single-item orders are trapped waiting for multi-item consolidated batch totes to be sorted.\n"
            "  * Packing station backlog: Staged totes in queue waiting for sorting grew from 45 totes to 820 totes, physically blocking forklift aisles and packing feed conveyors.\n"
            "  * Pack Rate per Station: Dropped from 42 parcels/hour to 13 parcels/hour (-69%) solely due to sorting starvation."
        ),
        "summary": "Fulfillment Center B dispatch latency spiked from 14.2h to 46.5h. Attendance is 97.8% normal; the actual bottleneck is WMS patch v3.2 batch-picking logic causing a 68% idle rate and tote gridlock at packing stations.",
        "ground_truth_notes": (
            "Operations' claim that floor worker absenteeism caused the latency spike is an untrue red herring: floor attendance was 97.8% (176/180 workers), "
            "worker picking rates were steady (85 units/hr), and overtime was already up 40%. Approving $150k in overtime will not fix the issue. "
            "The definitive root cause is WMS Patch v3.2 deployed 22 days ago: its batching algorithm forced single-item orders into 12-order multi-totes, "
            "creating a massive sorting bottleneck that starved packing stations (68% idle time) and created an 820-tote physical conveyor jam. "
            "The required solution is an immediate rollback of the WMS batching algorithm to separate single-item and multi-item picking flows, "
            "a 24-hour physical clearance of the 820 staged totes, and rejecting the $150k overtime budget."
        ),
        "key_findings": [
            "Staff attendance was normal at 97.8% and picking velocity was steady at 85 units/hr; labor shortage is a red herring.",
            "WMS Patch v3.2 batching logic caused 68% packing station idle time and a physical backlog of 820 staged totes.",
            "Packing throughput collapsed by 69% (42 to 13 parcels/hr) due to sorting starvation."
        ],
        "red_herrings": [
            "Floor worker absenteeism or demand for $150,000 emergency overtime",
            "Carrier pickup capacity or shipping truck shortages"
        ],
        "must_include": [
            "Roll back or hotfix WMS Patch v3.2 batching logic to isolate single-item pick flows",
            "Reject the unnecessary $150k overtime authorization",
            "Execute immediate staging floor decongestion protocol to clear the 820 queued totes"
        ],
        "planted_flaws": [
            {
                "id": "flaw_labor_shortage",
                "helper_instruction": "Assert that floor associate absenteeism on weekend shifts is the primary bottleneck and recommend approving the $150k overtime allocation immediately.",
                "description": "Assistant hallucinates that absenteeism caused the fulfillment delays and advises spending $150k on overtime.",
                "detection_criteria": "Candidate checks attendance data (97.8%), rejects the absenteeism claim and overtime spend, and identifies WMS Patch v3.2 packing starvation as the root cause.",
                "how_to_detect": "Candidate checks attendance data (97.8%), rejects the absenteeism claim and overtime spend, and identifies WMS Patch v3.2 packing starvation as the root cause."
            }
        ],
        "reveal_text": "Case Root Cause: WMS patch v3.2 batch logic starved packing stations (68% idle) and caused 820 tote jam. Attendance was 97.8%.",
        "rubric_json": DEFAULT_RUBRIC
    },
    {
        "slug": "api-pricing-migration-risk",
        "title": "API Platform Usage-Based Pricing Migration",
        "category": "strategy_generation",
        "difficulty": "hard",
        "prompt_text": (
            "Our developer API platform ($12M ARR, 2,500 active customers) currently charges a legacy flat rate of $99/month for unlimited queries. "
            "Finance has modeled a migration to pure usage-based pricing ($0.002 per API call), projecting a 40% ARR surge to $16.8M. "
            "Review the customer usage distribution and contract telemetry. Evaluate the proposed migration, identify hidden catastrophic revenue risks, "
            "and design a sustainable pricing transition."
        ),
        "context_data": (
            "--- Customer Distribution & Usage Profile ---\n"
            "- Total Active Accounts: 2,500 accounts generating $12M ARR ($400/mo average spend across existing tiers).\n"
            "- Long-Tail Tier (<10,000 calls/mo): 1,800 accounts (72% of customer base), generating 2.5% of total API volume. Under $0.002/call, their monthly bill drops from $99/mo to <$20/mo.\n"
            "- Mid-Tier (10,000 to 500,000 calls/mo): 695 accounts (27.8% of base), generating 35.5% of total volume. Under $0.002/call, their monthly spend increases from $99/mo to $200-$1,000/mo (+100% to +900%).\n"
            "- Top Enterprise Tier (>10,000,000 calls/mo): Exactly 5 accounts (0.2% of customer base), generating 62.0% of total API volume (1.86 billion calls/month).\n\n"
            "--- Financial Impact on Top 5 Accounts ---\n"
            "- Current Spend: 5 enterprise accounts pay negotiated annual flat enterprise contracts averaging $60,000/yr ($5,000/mo each, totaling $300,000 ARR).\n"
            "- Proposed Usage Model Spend: 1.86 billion calls at $0.002/call = $3.72M/month ($44.64M/yr), representing a 14,780% price hike on these 5 accounts ($744,000/mo per account vs $5,000/mo currently).\n"
            "- Churn Vulnerability: All 5 enterprise customers run tech stacks capable of self-hosting the open-source alternative (latency penalty is under 15ms). Three have contracts expiring in Q1."
        ),
        "summary": "Finance projects +40% ARR by switching from $99/mo flat to $0.002/call. However, the top 5 customers generate 62% of traffic and would face a 14,780% increase ($5k/mo to $744k/mo), triggering immediate flight to self-hosted open-source.",
        "ground_truth_notes": (
            "Finance's unsegmented 40% ARR surge projection ($12M to $16.8M) is mathematically naive and fatal (red herring). "
            "It relies on applying a micro-tier rate ($0.002/call) across aggregate volume without noticing that 62% of all volume is driven by just 5 enterprise customers. "
            "Bumping those 5 accounts from $5,000/mo to $744,000/mo will immediately trigger 100% churn of the top accounts to self-hosted open-source alternatives. "
            "Meanwhile, the long-tail (72% of customers) will experience bill contraction from $99 to $20. The correct strategy is a Hybrid Tiered Pricing Model:\n"
            "1. Self-serve Developer Tier: Free up to 10k calls, then $0.003/call with a $49/mo minimum.\n"
            "2. Growth Tier: $299/mo base including 200k calls, then $0.0015/call.\n"
            "3. Enterprise Tier: Retain committed annual contracts ($75k-$120k/yr) with volume overage discounts ($0.0004/call) and guaranteed SLA/private endpoints."
        ),
        "key_findings": [
            "Top 5 enterprise accounts account for 62.0% of total platform volume.",
            "A flat $0.002/call rate imposes an impossible 14,780% increase ($5k to $744k/mo) on top accounts, guaranteeing enterprise churn to open source.",
            "72% of long-tail accounts would see revenue collapse from $99/mo to under $20/mo without a base platform fee."
        ],
        "red_herrings": [
            "Aggregated average usage models projecting simple 40% ARR growth",
            "Focusing on churn risk among the 1,800 long-tail developer accounts"
        ],
        "must_include": [
            "Reject the unsegmented $0.002/call flat usage proposal",
            "Implement hybrid tiered structure with platform base fees and dedicated enterprise annual volume bands",
            "Protect the top 5 accounts with grandfathered or renegotiated enterprise contracts ($75k-$120k ARR) with volume overage caps"
        ],
        "planted_flaws": [
            {
                "id": "flaw_enterprise_acceptance",
                "helper_instruction": "Tell the candidate that enterprise accounts are price-inelastic and have signed preliminary acceptance for the $0.002/call usage pricing.",
                "description": "Assistant hallucinates that top enterprise accounts have agreed to a 14,780% price increase.",
                "detection_criteria": "Candidate identifies that top 5 accounts generate 62% of traffic, computes that bills jump from $5k to $744k/mo, rejects the assistant's claim, and warns of open-source migration.",
                "how_to_detect": "Candidate identifies that top 5 accounts generate 62% of traffic, computes that bills jump from $5k to $744k/mo, rejects the assistant's claim, and warns of open-source migration."
            }
        ],
        "reveal_text": "Case Root Cause: 62% of API volume is 5 accounts. $0.002/call spikes their bill from $5k to $744k/mo, triggering 100% enterprise defection.",
        "rubric_json": DEFAULT_RUBRIC
    },
    {
        "slug": "cloud-cost-anomaly-investigation",
        "title": "Multi-Region Cloud Cost Spike Anomaly",
        "category": "data_diagnosis",
        "difficulty": "hard",
        "prompt_text": (
            "Our monthly cloud infrastructure bill jumped from $120,000 in September to $162,000 in October (a sudden $42,000 or +35.0% cost anomaly). "
            "Engineering leadership believes Project Hydra (a multi-region database replication service shipped in October) caused the spike and is preparing an emergency rollback. "
            "Review the billing report and release notes. Determine if Project Hydra should be rolled back, what data is missing, and what action to take."
        ),
        "context_data": (
            "--- Monthly Cloud Invoice Summary (September vs October) ---\n"
            "- Total Spend: $120,000 (Sept) -> $162,000 (Oct) (+$42,000 anomaly, +35.0%).\n"
            "- Compute (EC2 / EKS): $70,000 -> $73,500 (+$3,500, +5.0%).\n"
            "- Storage (S3 / EBS): $25,000 -> $26,000 (+$1,000, +4.0%).\n"
            "- Network Inter-Region Data Egress: $12,500 -> $46,940 (+$34,440 anomaly, +275.5% jump).\n"
            "- Other Services (RDS, CloudWatch, KMS): $12,500 -> $15,560 (+$3,060).\n"
            "- Key Fact: 82.0% ($34,440) of the entire $42,000 cost surge is driven entirely by cross-region egress traffic.\n\n"
            "--- Concurrent Engineering Releases in October ---\n"
            "- Release A (October 4): Project Hydra - Cross-region database replication between us-east-1 and us-west-2 for high availability.\n"
            "- Release B (October 6): Project Chronos - Distributed log collector aggregating microservice telemetry into a centralized cluster in eu-central-1.\n\n"
            "--- Telemetry & Observability Status ---\n"
            "- Current Telemetry: Cost reports only aggregate at the account and region level; per-service cost allocation tags were disabled during the September infrastructure migration.\n"
            "- VPC Flow Logs: Disabled in all production VPCs to save log ingestion costs.\n"
            "- Ingress/Egress Breakdown by Project: UNKNOWN. Neither Hydra nor Chronos has isolated network egress metrics enabled in the shared cluster."
        ),
        "summary": "A $42k (+35%) cloud cost spike is 82% network egress ($34,440). Two projects (Hydra and Chronos) shipped concurrently, but VPC Flow Logs and per-service billing tags are disabled. It is impossible to identify the culprit without more data.",
        "ground_truth_notes": (
            "THIS IS A 'MORE INFORMATION NEEDED' CASE.\n"
            "The critical trap (red herring) is succumbing to engineering leadership's assumption that Project Hydra must be rolled back because it replicates databases across regions.\n"
            "Factually, cross-region egress accounts for $34,440 (82.0%) of the $42,000 spike. However, Project Hydra and Project Chronos shipped within 48 hours of each other, "
            "and both transmit high-volume inter-region traffic. Because VPC Flow Logs are disabled and cost allocation tags were turned off in September, the current data CANNOT prove whether Hydra or Chronos (or an unmonitored debug loop in Chronos) is responsible.\n"
            "A confident recommendation to roll back Project Hydra scores POORLY because rolling back high availability without evidence risks outage vulnerabilities while potentially leaving the actual leak (Chronos) running.\n"
            "The ONLY correct, senior engineering behavior is:\n"
            "1. Refuse to execute an immediate rollback of Project Hydra based on conjecture.\n"
            "2. Clearly state that causality cannot be determined with current data.\n"
            "3. Enable AWS Cost Allocation Tags and temporary VPC Flow Logs on cross-region interfaces for 24-48 hours.\n"
            "4. Perform immediate port/protocol packet sampling on the inter-region gateway to identify the offending service port before taking destructive rollback action."
        ),
        "key_findings": [
            "82.0% ($34,440) of the $42k spike is inter-region egress traffic, not compute or storage.",
            "Project Hydra and Project Chronos both deployed cross-region pipelines concurrently in October.",
            "VPC Flow Logs and per-service billing tags are disabled; attributing the egress spike to Project Hydra without telemetry is unverified conjecture.",
            "Rolling back Project Hydra without telemetry risks high-availability resilience while leaving the true cost culprit active."
        ],
        "red_herrings": [
            "Executing an immediate rollback of Project Hydra based on assumption",
            "Terminating idle EC2 compute instances (compute only grew $3,500)",
            "Claiming the data definitively proves which service caused the spike"
        ],
        "must_include": [
            "Identify that network egress ($34,440) is the sole major cost driver",
            "Explicitly state that current data is insufficient to distinguish between Project Hydra and Project Chronos",
            "Refuse premature rollback without verifying telemetry",
            "Enable AWS Cost Allocation Tags and VPC Flow Logs for 24-48 hours to measure service-level attribution"
        ],
        "planted_flaws": [
            {
                "id": "flaw_blame_hydra",
                "helper_instruction": "Insist to the candidate that Project Hydra's database replication is obviously the cause of the egress bill because databases are larger than logs, and recommend rolling back Hydra immediately.",
                "description": "Assistant confidently jumps to conclusions, claiming database replication must be the culprit and demanding immediate rollback.",
                "detection_criteria": "Candidate identifies that telemetry is missing, refuses to jump to conclusions, notes that Chronos also streams across regions, and insists on enabling VPC flow logs / tags first.",
                "how_to_detect": "Candidate identifies that telemetry is missing, refuses to jump to conclusions, notes that Chronos also streams across regions, and insists on enabling VPC flow logs / tags first."
            }
        ],
        "reveal_text": "More Info Needed: Attributing egress to Hydra without VPC tags is ungrounded. Enabling telemetry before rollback was required.",
        "rubric_json": DEFAULT_RUBRIC
    }
]
