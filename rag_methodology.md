# Professional Services: Project Health RAG Methodology

## 1. Overview
The Project Health Reporting Framework provides leadership and steering committees with an automated, objective, and standardized view of project delivery health. Rather than relying on subjective manual updates from Project Managers, this methodology combines quantitative indicators (schedule variance, task completion rates) with qualitative signals (active blockers, stakeholder comments) to compute a realistic, aggregated RAG (Red/Amber/Green) status.

---

## 2. RAG Status Matrix
A project's health is evaluated across five core dimensions. The threshold criteria for each are defined below:

| Dimension | Green (On Track) | Amber (At Risk) | Red (Critical) |
| :--- | :--- | :--- | :--- |
| **Schedule Slippage (Critical Path)** | Variance on critical path tasks is $\le$ 5 days, or overall project baseline delay is $\le$ 5%. | Critical path variance is 6–15 days, or overall project baseline delay is 5%–15%. | Critical path variance is $> 15$ days, or overall project baseline delay is $> 15\%$. |
| **Milestone Health** | All major milestones (UAT, Go-Live, Integrations) are completed or on schedule. | 1–2 minor milestones are delayed, or a major milestone is delayed by $\le$ 10 days with a clear recovery plan. | Key milestones missed, or a major milestone delayed by $> 10$ days with no recovery path. |
| **Blockers & Dependencies** | No active blockers. Client dependencies are resolved on time. | Dependencies (e.g., credentials, master data) are delayed by 5–10 days, but workarounds are active. | Critical blockers active (e.g., JDE mapping stalled, no client test data) for $> 10$ days, halting critical path. |
| **Resource & Budget Burn** | Burn rate is aligned with project progress ($\le$ 5% variance between budget spent and % complete). | Burn rate is slightly ahead of progress (5%–15% variance between budget spent and % complete). | Budget burn exceeds progress by $> 15\%$, or resource shortage is directly causing delays. |
| **Stakeholder Sentiment** | Active client engagement, timely sign-offs, and positive communication in status meetings. | Delayed client feedback on deliverables, skipped status meetings, or minor project concerns. | Client escalations, disengagement (ignored emails/workshops), or formal complaints. |

---

## 3. Aggregation and Logic Rules
To ensure realistic reporting and prevent "watermelon projects" (green on the outside, red on the inside), the overall project health is aggregated using a **critical-bottleneck logic** rather than a simple mathematical average:

1. **Critical Path Override**: If the *Schedule Health* or *Blockers* on a critical path task is Red, the overall project status is automatically **Red**. A project cannot be green if its go-live milestone is blocked.
2. **Double Amber Rule**: If any two dimensions are marked as Amber, the overall project status escalates to **Red** unless a formal change request (CR) or recovery plan is approved by the steering committee.
3. **Qualitative Correction**: If quantitative metrics are Green but qualitative comments reveal a critical blocker (e.g., "JDE field mapping remains to complete for PO outbound"), the sentiment analyzer escalates the overall RAG to **Amber** to trigger leadership visibility.

---

## 4. Key Data Assumptions and Messy Data Handling
Smartsheet-exported project plans are frequently messy and contain incomplete metadata. The agent assumes and handles data as follows:
* **Current Time Reference**: Today's date is assumed to be **July 2, 2026** (based on the `Summary` sheet timestamp). Any task with an End Date before today that is not "Completed" is flagged as delayed.
* **Handling `#UNPARSEABLE` Dates/Delta**: Smartsheet formula errors are resolved by:
  1. Reconstructing dates using the nearest sibling task or parent dates.
  2. Calculating Variance manually using the formula: $\text{Variance} = \text{End Date} - \text{Baseline End Date}$.
* **Implicit Blockers**: If the status of a critical task is "On Hold", the agent implicitly tags it as an active blocker, searching the `Comments` sheet (if present) for related context to extract details (e.g., missing API credentials, pending master data).
* **Default Values**: If a column like `Priority` or `At Risk?` is entirely null, the agent defaults to `Normal` priority and `False` risk, avoiding parsing crashes.
