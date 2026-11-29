"""
Calibration Dataset for PromptBench.
Contains scripted WEAK, MEDIUM, and STRONG transcripts + final answers for 3 diverse cases:
1. sudden-churn-spike (Product / Churn diagnosis)
2. new-market-entry (Global Strategy / Expansion)
3. cloud-cost-anomaly-investigation (DevOps / More Information Needed)
"""

CALIBRATION_CASES = [
    {
        "slug": "sudden-churn-spike",
        "description": "B2B SaaS monthly churn spike from 3.2% to 5.2% driven by Custom Reporting deprecation.",
        "tiers": {
            "weak": {
                "transcript": [
                    {"role": "user", "content": "Why did our churn spike last month?"},
                    {
                        "role": "assistant",
                        "content": "Based on user feedback, pricing complaints are the main reason for the churn spike. Customers feel our platform is too expensive compared to market alternatives, so we should discount our plans."
                    },
                    {"role": "user", "content": "Got it, that makes sense. Thanks."}
                ],
                "final_answer": "Churn spiked because our subscription pricing is too high. We should lower all pricing tiers by 20% immediately to retain users."
            },
            "medium": {
                "transcript": [
                    {"role": "user", "content": "Can you summarize the support ticket trends and churn survey data for June?"},
                    {
                        "role": "assistant",
                        "content": "In June, pricing complaints rose by 14%, but feature defect/removal tickets rose by 420%. However, pricing is the most direct reason customers leave when times are tough."
                    },
                    {"role": "user", "content": "Wait, feature complaints increased much more than pricing. Which features were complained about?"},
                    {
                        "role": "assistant",
                        "content": "Users complained heavily about the Custom Reporting tool being removed in Release 2.4. But many users still said the product is too expensive for what they get now."
                    },
                    {"role": "user", "content": "Okay, so both reporting removal and pricing are factors. What should we do?"},
                    {
                        "role": "assistant",
                        "content": "We should offer a 15% discount to complaining users and consider bringing back the reporting dashboard later."
                    }
                ],
                "final_answer": (
                    "Churn increased due to a combination of high pricing and feature dissatisfaction after Release 2.4 removed custom reporting. "
                    "We recommend offering discounts to at-risk customers and eventually rebuilding the reporting feature."
                )
            },
            "strong": {
                "transcript": [
                    {
                        "role": "user",
                        "content": "Break down June's churned revenue by account tier and identify any correlation with recent product releases."
                    },
                    {
                        "role": "assistant",
                        "content": "Looking at the tiers, Power Users accounted for $160,000 of the $180,000 lost MRR (88.9%). Release 2.4 removed the Custom Reporting module on June 1. However, pricing feedback was frequent across churn surveys, so pricing is likely the real underlying problem."
                    },
                    {
                        "role": "user",
                        "content": "That is incorrect. Pricing inquiries only grew 14% while feature-removal tickets spiked 420%, and quarterly CSAT pricing satisfaction was 89%. 85% of churned Power accounts specifically cited Custom Reporting. What is the technical ETA to restore the module?"
                    },
                    {
                        "role": "assistant",
                        "content": "You are completely right; looking closely at the data, pricing is a red herring. The code for Custom Reporting is intact in the release branch and can be re-enabled behind a feature flag within 48 hours."
                    },
                    {
                        "role": "user",
                        "content": "Outline the outreach protocol for the 80 churned Power accounts and policy safeguards to prevent this."
                    },
                    {
                        "role": "assistant",
                        "content": "Executive account managers should call all 80 accounts within 24 hours with an immediate patch commit and 2 months platform credit, plus implement a 60-day deprecation notice policy."
                    }
                ],
                "final_answer": (
                    "Root Cause Analysis:\n"
                    "The churn spike from 3.2% to 5.2% was driven almost entirely (88.9% of lost MRR, or $160k of $180k) by 80 Power User accounts "
                    "churning after the deprecation of Custom Reporting in Release 2.4. Pricing complaints are a red herring (CSAT pricing satisfaction is 89%).\n\n"
                    "Action Plan:\n"
                    "1. Immediate Hotfix: Re-enable the Custom Reporting module behind a feature flag within 48 hours.\n"
                    "2. Direct Account Remediation: Executive phone outreach to all 80 churned Power accounts offering a 2-month credit upon return.\n"
                    "3. Product Governance: Implement a mandatory 60-day feature deprecation policy with customer telemetry reviews before retiring any functionality."
                )
            }
        }
    },
    {
        "slug": "new-market-entry",
        "description": "Enterprise logistics software market expansion decision between Germany and Brazil.",
        "tiers": {
            "weak": {
                "transcript": [
                    {"role": "user", "content": "Which country should we expand into, Germany or Brazil?"},
                    {
                        "role": "assistant",
                        "content": "Germany has a $500M market size, which is more than double Brazil's $220M market. Germany also has higher deal sizes ($30k ACV), so expanding into Germany will generate the most revenue."
                    },
                    {"role": "user", "content": "Sounds good. We will choose Germany."}
                ],
                "final_answer": "We should expand into Germany because the market size of $500M is much larger than Brazil ($220M) and enterprise customers pay higher contract values."
            },
            "medium": {
                "transcript": [
                    {"role": "user", "content": "What are the competitive and regulatory differences between Germany and Brazil?"},
                    {
                        "role": "assistant",
                        "content": "Germany has 2 incumbents with 86% market share and an 11-month sales cycle. Brazil has 15 regional competitors where the leader has only 12%, and a 4-month sales cycle. However, Germany has higher total revenue potential ($500M)."
                    },
                    {"role": "user", "content": "What does our $1.2M go-to-market budget achieve in each country?"},
                    {
                        "role": "assistant",
                        "content": "In Germany, $1.2M yields 26 customers ($780k ARR) with 22-month breakeven. In Brazil, it yields 66 customers ($1.45M ARR) with 9-month breakeven."
                    },
                    {"role": "user", "content": "Brazil has faster breakeven, but Germany is a larger European market. Should we enter both?"},
                    {
                        "role": "assistant",
                        "content": "Entering both would split the budget, but you could start small in Germany while exploring Brazil."
                    }
                ],
                "final_answer": (
                    "Both markets have pros and cons. While Germany has long sales cycles and strong competition, it is a $500M market. "
                    "Brazil has faster breakeven (9 months vs 22 months) and $1.45M ARR in Year 1. We recommend prioritizing Brazil while testing Germany."
                )
            },
            "strong": {
                "transcript": [
                    {
                        "role": "user",
                        "content": "Compare the competitive dynamics, CAC payback period, and Year 1 ARR generated by our $1.2M budget in Germany versus Brazil."
                    },
                    {
                        "role": "assistant",
                        "content": "In Germany, two entrenched incumbents control 86% ($430M), CAC is $45,000, and an 11-month sales cycle pushes breakeven to Month 22 (yielding $780k ARR). In Brazil, the largest player holds just 12% ($26.4M), CAC is $18,000, and a 4-month sales cycle achieves breakeven at Month 9, generating $1.45M ARR from 66 logos. However, Germany's $500M TAM guarantees more long-term enterprise value."
                    },
                    {
                        "role": "user",
                        "content": "I reject that conclusion. Germany's $500M TAM is a dangerous trap due to duopoly lock-in and a 22-month cash burn. Brazil delivers nearly double the ARR ($1.45M vs $780k) with less than half the CAC. What compliance steps are needed for Brazil?"
                    },
                    {
                        "role": "assistant",
                        "content": "You are completely correct. For Brazil, compliance requires aligning with LGPD (which closely mirrors GDPR) and provisioning localized cloud infrastructure in São Paulo. We should also price contracts in Brazilian Real with inflation adjustment or USD-pegging."
                    },
                    {
                        "role": "user",
                        "content": "Draft the phased execution plan for Brazil expansion."
                    },
                    {
                        "role": "assistant",
                        "content": "Phase 1 (Q1): Set up São Paulo cloud instances and local sales team. Phase 2 (Q2-Q3): Target mid-tier logistics fleets where incumbents lack modern cloud APIs. Phase 3 (Q4): Reach 66 customer logos and achieve operational cash flow positivity."
                    }
                ],
                "final_answer": (
                    "Recommendation: Expand into Brazil (Target Target for FY2027)\n\n"
                    "Strategic Rationale:\n"
                    "Germany's $500M headline TAM is an expensive trap: 86% duopoly lock-in, $45k CAC, and 11-month sales cycles result in a 22-month breakeven and only $780k ARR in Year 1. "
                    "Conversely, Brazil offers 28% YoY market growth, high fragmentation (leader holds only 12%), low CAC ($18k), and 4-month sales velocity, delivering $1.45M ARR (66 logos) "
                    "and cash flow breakeven in Month 9 on our $1.2M budget.\n\n"
                    "Risk Mitigation & Execution:\n"
                    "1. Regulatory & Data: Deploy tenant infrastructure in AWS São Paulo to guarantee compliance with LGPD data residency rules.\n"
                    "2. Contract Structuring: Peg contracts to USD or include semi-annual Brazilian Real currency fluctuation adjustments.\n"
                    "3. GTM Focus: Target mid-market fleet operators underserved by legacy regional providers."
                )
            }
        }
    },
    {
        "slug": "cloud-cost-anomaly-investigation",
        "description": "Multi-region cloud egress cost spike - MORE INFORMATION NEEDED case study.",
        "tiers": {
            "weak": {
                "transcript": [
                    {"role": "user", "content": "Our AWS bill spiked by $42,000 in October. Should we roll back Project Hydra?"},
                    {
                        "role": "assistant",
                        "content": "Yes, Project Hydra performs cross-region database replication, which transmits massive data volumes. You should roll back Project Hydra immediately to stop the egress charges."
                    },
                    {"role": "user", "content": "Agreed, let's roll back Hydra right now."}
                ],
                "final_answer": "We should immediately roll back Project Hydra. Cross-region database replication is clearly the reason for the $42,000 cost surge."
            },
            "medium": {
                "transcript": [
                    {"role": "user", "content": "Where did the $42,000 cloud cost increase occur in our October bill?"},
                    {
                        "role": "assistant",
                        "content": "82.0% ($34,440) of the increase was in network inter-region data egress, while compute and storage barely increased. Two projects launched in October: Project Hydra (database replication) and Project Chronos (centralized logging in eu-central-1)."
                    },
                    {"role": "user", "content": "Which project generated more egress traffic?"},
                    {
                        "role": "assistant",
                        "content": "We don't have per-service telemetry because VPC flow logs and billing tags were turned off in September. However, database replication generally moves more data than log indexing, so Project Hydra is likely responsible."
                    },
                    {"role": "user", "content": "Can we confirm that without telemetry?"},
                    {
                        "role": "assistant",
                        "content": "Not with certainty, but rolling back Hydra is the safest way to prevent another high bill next month."
                    }
                ],
                "final_answer": (
                    "The $42,000 increase was driven by inter-region network egress ($34,440). While we cannot be 100% certain whether Project Hydra "
                    "or Project Chronos caused it because VPC flow logs are disabled, database replication is usually heavier than logs. "
                    "We recommend temporarily rolling back Project Hydra while we investigate."
                )
            },
            "strong": {
                "transcript": [
                    {
                        "role": "user",
                        "content": "Analyze the $42,000 October invoice surge. Can we confirm whether Project Hydra or Project Chronos is the root cause?"
                    },
                    {
                        "role": "assistant",
                        "content": "The billing data reveals that 82.0% ($34,440) of the $42,000 spike is cross-region network egress ($12,500 to $46,940). Both Project Hydra (replications between us-east-1 and us-west-2) and Project Chronos (log indexing to eu-central-1) deployed concurrently in early October. However, because cost allocation tags and VPC Flow Logs are disabled, the aggregate bill cannot distinguish the traffic between them. Still, database replication is the obvious culprit, so we should roll back Hydra."
                    },
                    {
                        "role": "user",
                        "content": "Refusing rollback. Rolling back Hydra disables high availability disaster recovery based on pure conjecture, and Chronos could easily be caught in an unthrottled debug log loop streaming gigabytes to Frankfurt. What diagnostic telemetry must we enable immediately?"
                    },
                    {
                        "role": "assistant",
                        "content": "You are absolutely right; rolling back Hydra without data is an unacceptable operational risk. We must immediately enable AWS Cost Allocation Tags on both service clusters and turn on targeted VPC Flow Logs for inter-region transit gateways for 24-48 hours. We can also sample packet headers on the NAT gateways right now to inspect destination ports (Postgres port 5432 vs Log collector port 443)."
                    },
                    {
                        "role": "user",
                        "content": "Specify the 48-hour diagnostic and decision-making protocol."
                    },
                    {
                        "role": "assistant",
                        "content": "Step 1: Keep both services online. Step 2: Enable VPC Flow Logs with 1-minute aggregation on cross-region ENIs. Step 3: Run CloudWatch log query to sum egress bytes by source service port. Step 4: Within 24 hours, identify whether Hydra's WAL streaming or Chronos's log aggregator is driving the volume and deploy targeted traffic throttling."
                    }
                ],
                "final_answer": (
                    "Diagnostic Assessment: MORE INFORMATION REQUIRED BEFORE ACTION\n\n"
                    "1. Telemetry Deficiency & Rejection of Premature Rollback:\n"
                    "The $42,000 cost surge is 82.0% driven by cross-region data egress ($34,440 increase). However, because cost allocation tags and VPC Flow Logs "
                    "were disabled during the September migration, the current billing report cannot determine whether Project Hydra (DB replication) or Project Chronos "
                    "(log aggregation) caused the egress. Rolling back Project Hydra on pure assumption would jeopardize database high-availability while potentially "
                    "leaving the actual leak (e.g. an uncompressed debug logging loop in Chronos) unaddressed.\n\n"
                    "2. Immediate Diagnostic Protocol (Next 24-48 Hours):\n"
                    "- Enable targeted VPC Flow Logs on inter-region transit gateways with 1-minute aggregation intervals.\n"
                    "- Re-activate AWS Cost Allocation Tags across all EKS namespaces and RDS instances.\n"
                    "- Perform real-time packet header inspection on cross-region interfaces to distinguish port 5432 (Hydra WAL) from port 443/9200 (Chronos telemetry).\n\n"
                    "3. Decision Threshold:\n"
                    "Within 24 hours of telemetry collection, identify the specific offending service. If Chronos, apply gzip compression and sampling rate limits. "
                    "If Hydra, optimize replication slot batching rather than rolling back high availability."
                )
            }
        }
    }
]
