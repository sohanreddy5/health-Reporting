import os
import sys
from parser import load_project_data
from config import PROJECT_PLAN_B, PROJECT_PLAN_S2P, OUTPUT_DIR, REFERENCE_TODAY

def get_slide_html(project_b_data, project_s2p_data):
    """
    Compiles the HTML and CSS presentation content using parsed project data.
    """
    summary_b = project_b_data.get("summary", {})
    summary_s2p = project_s2p_data.get("summary", {})
    
    # Extract metrics
    unisan_comp = summary_b.get("pct_complete", 0.0) * 100
    otk_comp = summary_s2p.get("pct_complete", 0.0) * 100
    
    total_tasks = (
        summary_b.get("not_started", 0) + summary_b.get("in_progress", 0) + summary_b.get("completed", 0) +
        summary_s2p.get("not_started", 0) + summary_s2p.get("in_progress", 0) + summary_s2p.get("completed", 0)
    )
    
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Zycus Portfolio Health Synthesis - July 2026</title>
    <!-- Google Fonts for premium typography -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    
    <style>
        :root {{
            --bg-gradient: linear-gradient(135deg, #070913 0%, #0c0f24 50%, #1a153b 100%);
            --card-bg: rgba(15, 20, 42, 0.7);
            --card-border: rgba(255, 255, 255, 0.07);
            --text-main: #f3f4f6;
            --text-muted: #9ca3af;
            --primary: #6366f1;
            --primary-glow: rgba(99, 102, 241, 0.3);
            --red: #ef4444;
            --red-glow: rgba(239, 68, 68, 0.2);
            --yellow: #f59e0b;
            --yellow-glow: rgba(245, 158, 11, 0.2);
            --green: #10b981;
            --green-glow: rgba(16, 185, 129, 0.2);
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}

        body {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            background: var(--bg-gradient);
            color: var(--text-main);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            overflow: hidden;
        }}

        /* Presentation Wrapper */
        .presentation-container {{
            position: relative;
            width: 100%;
            max-width: 1200px;
            height: 675px; /* 16:9 Aspect Ratio */
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }}

        /* Slide Styles */
        .slide {{
            display: none;
            width: 100%;
            height: 100%;
            background: var(--card-bg);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border: 1px solid var(--card-border);
            border-radius: 24px;
            padding: 48px;
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.4);
            flex-direction: column;
            justify-content: space-between;
            animation: slideIn 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;
            position: relative;
        }}

        .slide.active {{
            display: flex;
        }}

        @keyframes slideIn {{
            from {{
                opacity: 0;
                transform: translateY(30px) scale(0.98);
            }}
            to {{
                opacity: 1;
                transform: translateY(0) scale(1);
            }}
        }}

        /* Slide Header */
        .slide-header {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
            padding-bottom: 16px;
        }}

        .slide-title-wrapper {{
            display: flex;
            flex-direction: column;
        }}

        .category-tag {{
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 2px;
            color: var(--primary);
            margin-bottom: 6px;
        }}

        .slide-title {{
            font-family: 'Outfit', sans-serif;
            font-size: 32px;
            font-weight: 700;
            letter-spacing: -0.5px;
            background: linear-gradient(to right, #ffffff, #d1d5db);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}

        .slide-meta {{
            font-size: 12px;
            color: var(--text-muted);
            text-align: right;
        }}

        /* Slide Body */
        .slide-body {{
            flex-grow: 1;
            display: flex;
            padding: 24px 0;
            gap: 32px;
            align-items: center;
        }}

        /* Slide Footer */
        .slide-footer {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-top: 1px solid rgba(255, 255, 255, 0.05);
            padding-top: 16px;
            font-size: 12px;
            color: var(--text-muted);
        }}

        .logo {{
            font-weight: 700;
            letter-spacing: 0.5px;
            color: #ffffff;
            display: flex;
            align-items: center;
            gap: 6px;
        }}

        .logo span {{
            color: var(--primary);
        }}

        /* Grid Layouts */
        .grid-2 {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 24px;
            width: 100%;
        }}

        .grid-3 {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 20px;
            width: 100%;
        }}

        /* UI Cards */
        .glass-card {{
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid rgba(255, 255, 255, 0.05);
            border-radius: 16px;
            padding: 24px;
            transition: all 0.3s ease;
        }}

        .glass-card:hover {{
            transform: translateY(-2px);
            border-color: rgba(255, 255, 255, 0.1);
            background: rgba(255, 255, 255, 0.04);
        }}

        .card-header {{
            font-size: 14px;
            font-weight: 600;
            color: var(--primary);
            margin-bottom: 12px;
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .card-value {{
            font-family: 'Outfit', sans-serif;
            font-size: 38px;
            font-weight: 700;
            margin-bottom: 8px;
        }}

        .card-desc {{
            font-size: 13px;
            color: var(--text-muted);
            line-height: 1.5;
        }}

        /* Badges */
        .badge {{
            display: inline-flex;
            align-items: center;
            padding: 4px 12px;
            border-radius: 99px;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}

        .badge-red {{
            background: var(--red-glow);
            color: var(--red);
            border: 1px solid rgba(239, 68, 68, 0.3);
        }}

        .badge-yellow {{
            background: var(--yellow-glow);
            color: var(--yellow);
            border: 1px solid rgba(245, 158, 11, 0.3);
        }}

        .badge-green {{
            background: var(--green-glow);
            color: var(--green);
            border: 1px solid rgba(16, 185, 129, 0.3);
        }}

        /* Navigation Controls */
        .controls-container {{
            position: absolute;
            bottom: 30px;
            display: flex;
            align-items: center;
            gap: 16px;
            z-index: 100;
        }}

        .nav-btn {{
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.08);
            color: #ffffff;
            width: 44px;
            height: 44px;
            border-radius: 50%;
            cursor: pointer;
            display: flex;
            justify-content: center;
            align-items: center;
            transition: all 0.2s ease;
            outline: none;
        }}

        .nav-btn:hover {{
            background: var(--primary);
            border-color: var(--primary);
            box-shadow: 0 0 15px var(--primary-glow);
            transform: scale(1.05);
        }}

        .slide-dots {{
            display: flex;
            gap: 8px;
        }}

        .dot {{
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.2);
            cursor: pointer;
            transition: all 0.2s ease;
        }}

        .dot.active {{
            background: var(--primary);
            width: 24px;
            border-radius: 4px;
        }}

        /* Presentation Helper Text */
        .keyboard-hint {{
            position: absolute;
            bottom: 10px;
            font-size: 11px;
            color: rgba(255, 255, 255, 0.3);
            pointer-events: none;
        }}

        /* Custom Lists */
        ul.custom-list {{
            list-style: none;
        }}

        ul.custom-list li {{
            position: relative;
            padding-left: 20px;
            margin-bottom: 10px;
            font-size: 14px;
            line-height: 1.5;
            color: var(--text-main);
        }}

        ul.custom-list li::before {{
            content: "•";
            color: var(--primary);
            font-weight: bold;
            font-size: 18px;
            position: absolute;
            left: 0;
            top: -2px;
        }}

        /* Title Slide Layout */
        .title-slide {{
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            text-align: center;
            height: 100%;
        }}

        .title-slide h1 {{
            font-family: 'Outfit', sans-serif;
            font-size: 48px;
            font-weight: 700;
            margin-bottom: 16px;
            line-height: 1.15;
            background: linear-gradient(135deg, #ffffff 0%, #a5b4fc 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}

        .title-slide h2 {{
            font-size: 18px;
            font-weight: 400;
            color: var(--text-muted);
            margin-bottom: 48px;
            max-width: 700px;
        }}

        .title-meta {{
            display: flex;
            gap: 48px;
            font-size: 13px;
            color: var(--text-muted);
            border-top: 1px solid rgba(255, 255, 255, 0.08);
            padding-top: 24px;
        }}

        .title-meta-item strong {{
            color: #ffffff;
            display: block;
            margin-bottom: 4px;
        }}
    </style>
</head>
<body>

    <div class="presentation-container">

        <!-- SLIDE 1: TITLE SLIDE -->
        <div class="slide title-slide active" id="slide-1">
            <div class="category-tag">Zycus Professional Services</div>
            <h1>Portfolio Health Synthesis</h1>
            <h2>Mid-Year Performance Audit: Systemic Delivery Trends, Integration Bottlenecks, and Steering Committee Recommendations</h2>
            
            <div class="title-meta">
                <div class="title-meta-item">
                    <strong>PREPARED FOR</strong>
                    VP & Leadership Team
                </div>
                <div class="title-meta-item">
                    <strong>REFERENCE DATE</strong>
                    July 2, 2026
                </div>
                <div class="title-meta-item">
                    <strong>PORTFOLIO SCOPE</strong>
                    UniSan S2P & Outokumpu S2P
                </div>
            </div>
            
            <div style="position: absolute; bottom: 30px; font-size: 11px; color: var(--text-muted);">
                Interactive Slide Deck • Press <strong>Space</strong> or <strong>Right Arrow</strong> to advance
            </div>
        </div>

        <!-- SLIDE 2: EXECUTIVE SUMMARY -->
        <div class="slide" id="slide-2">
            <div class="slide-header">
                <div class="slide-title-wrapper">
                    <div class="category-tag">Portfolio Status</div>
                    <div class="slide-title">Executive Portfolio Summary</div>
                </div>
                <div class="slide-meta">
                    Report Date: July 2, 2026<br>
                    PS Delivery Team
                </div>
            </div>
            
            <div class="slide-body">
                <div class="grid-2">
                    <div class="glass-card" style="display: flex; flex-direction: column; justify-content: space-between;">
                        <div>
                            <div class="card-header">
                                <span class="badge badge-red" style="font-size: 10px;">Portfolio Health: RED</span>
                            </div>
                            <div class="card-value">100%</div>
                            <p class="card-desc" style="font-size: 14px; margin-top: 8px;">
                                <strong>Both active projects have been escalated to Red.</strong> 
                                While Smartsheet reported Outokumpu as Green, a detailed critical path audit revealed a <strong>-81 day delay</strong> in Phase 2 (P2P), triggering a manual override.
                            </p>
                        </div>
                        <div style="border-top: 1px solid rgba(255, 255, 255, 0.05); padding-top: 16px; margin-top: 16px;">
                            <span style="color: var(--text-muted); font-size: 11px;">Total Tasks Audited:</span>
                            <strong style="color: white; font-size: 14px;">{total_tasks}</strong>
                        </div>
                    </div>
                    
                    <div class="glass-card" style="display: flex; flex-direction: column; gap: 16px;">
                        <div style="font-size: 14px; font-weight: 600; color: #ffffff; border-bottom: 1px solid rgba(255,255,255,0.05); padding-bottom: 8px;">
                            Project Status Breakdown
                        </div>
                        <div>
                            <div style="display: flex; justify-content: space-between; margin-bottom: 6px; font-size: 13px;">
                                <span>UniSan S2P (Rajat Bothra)</span>
                                <span class="badge badge-red">RED (44% Comp)</span>
                            </div>
                            <p class="card-desc">Slipped in Training Phase I. Blocked by SAP integration design (TDDs) and client delay in supplier bulk upload files.</p>
                        </div>
                        <div style="margin-top: 8px;">
                            <div style="display: flex; justify-content: space-between; margin-bottom: 6px; font-size: 13px;">
                                <span>Outokumpu S2P (Aftab Hashambhai)</span>
                                <span class="badge badge-red">RED (71% Comp)</span>
                            </div>
                            <p class="card-desc">Phase 1 S2C stable (92% complete, -6d slip), but Phase 2 P2P severely delayed (-81d slip) due to client master data and credentials blockers.</p>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="slide-footer">
                <div class="logo">Zycus <span>Professional Services</span></div>
                <div>Slide 2 of 6</div>
            </div>
        </div>

        <!-- SLIDE 3: SYSTEMIC TRENDS -->
        <div class="slide" id="slide-3">
            <div class="slide-header">
                <div class="slide-title-wrapper">
                    <div class="category-tag">Portfolio Trends</div>
                    <div class="slide-title">Cross-Project Systemic Trends</div>
                </div>
                <div class="slide-meta">
                    Root Cause Analysis<br>
                    July 2026 Portfolio Audit
                </div>
            </div>
            
            <div class="slide-body">
                <div class="grid-2">
                    <div class="glass-card">
                        <div class="card-header" style="color: var(--yellow);">
                            Trend 1: ERP Integration Mapping Lag
                        </div>
                        <p class="card-desc" style="font-size: 14px; margin-bottom: 16px;">
                            Both projects are experiencing severe delays at the intersection of core configuration and ERP integration. 
                        </p>
                        <ul class="custom-list">
                            <li><strong>UniSan SAP Integration</strong>: Development on staging is blocked because Technical Design Documents (TDD) for PO integration remain unsigned by the client.</li>
                            <li><strong>Outokumpu JDE Integration</strong>: JDE field mappings for PO Outbound and Goods Receipt (GR) Inbound remain incomplete.</li>
                            <li><em>Impact</em>: Configuration cannot be fully tested without mapping parameters, freezing downstream UAT.</li>
                        </ul>
                    </div>
                    
                    <div class="glass-card">
                        <div class="card-header" style="color: var(--yellow);">
                            Trend 2: Client Resource Bottlenecks
                        </div>
                        <p class="card-desc" style="font-size: 14px; margin-bottom: 16px;">
                            Client team over-commitment is the primary driver of timeline slippage across both projects.
                        </p>
                        <ul class="custom-list">
                            <li><strong>Outokumpu Resource Splitting</strong>: Onsite workshops and design conclusion dates were missed because the client business team was concurrently working on Phase 1 activities.</li>
                            <li><strong>UniSan Data Provisioning</strong>: Delayed supplier bulk upload template data blocks the staging environment upload.</li>
                            <li><em>Impact</em>: Zycus teams are waiting in "idle/standby" states, burning resource buffers.</li>
                        </ul>
                    </div>
                </div>
            </div>
            
            <div class="slide-footer">
                <div class="logo">Zycus <span>Professional Services</span></div>
                <div>Slide 3 of 6</div>
            </div>
        </div>

        <!-- SLIDE 4: EMERGING RISKS -->
        <div class="slide" id="slide-4">
            <div class="slide-header">
                <div class="slide-title-wrapper">
                    <div class="category-tag">Risk Registry</div>
                    <div class="slide-title">Critical & Emerging Risks</div>
                </div>
                <div class="slide-meta">
                    Exposure Assessment<br>
                    Portfolio Level
                </div>
            </div>
            
            <div class="slide-body">
                <div class="grid-3">
                    <div class="glass-card" style="border-top: 3px solid var(--red);">
                        <div class="card-header" style="color: var(--red);">
                            Integration Credentials Blocked
                        </div>
                        <p class="card-desc" style="font-size: 13px; margin-top: 8px;">
                            <strong>DUNS & BRADSTREET (Outokumpu)</strong><br><br>
                            The D&B integration setup (Row 144) is completely halted because the client has failed to provide credentials. 
                            <br><br>
                            <strong>Status</strong>: On Hold.<br>
                            <strong>Exposure</strong>: High. Staging validation is stalled.
                        </p>
                    </div>
                    
                    <div class="glass-card" style="border-top: 3px solid var(--red);">
                        <div class="card-header" style="color: var(--red);">
                            Master Data Delay
                        </div>
                        <p class="card-desc" style="font-size: 13px; margin-top: 8px;">
                            <strong>OUTOKUMPU P2P DATA</strong><br><br>
                            Master Data (Row 292) and CULT table/Workflow details (Row 293) have not been shared by Outokumpu team.
                            <br><br>
                            <strong>Status</strong>: Overdue.<br>
                            <strong>Exposure</strong>: Critical. Stalls P2P build phase, delaying go-live into Q1 2027.
                        </p>
                    </div>
                    
                    <div class="glass-card" style="border-top: 3px solid var(--yellow);">
                        <div class="card-header" style="color: var(--yellow);">
                            Resource Standby Costs
                        </div>
                        <p class="card-desc" style="font-size: 13px; margin-top: 8px;">
                            <strong>ZYCUS STANDBY BURN</strong><br><br>
                            With configuration documentation stalled at UniSan (Row 155) and JDE mappings pending at Outokumpu, Zycus consultants are on standby.
                            <br><br>
                            <strong>Status</strong>: Active.<br>
                            <strong>Exposure</strong>: Medium. Risks project margin erosion due to extended support cycles.
                        </p>
                    </div>
                </div>
            </div>
            
            <div class="slide-footer">
                <div class="logo">Zycus <span>Professional Services</span></div>
                <div>Slide 4 of 6</div>
            </div>
        </div>

        <!-- SLIDE 5: RECOMMENDATIONS -->
        <div class="slide" id="slide-5">
            <div class="slide-header">
                <div class="slide-title-wrapper">
                    <div class="category-tag">Strategic Direction</div>
                    <div class="slide-title">Executive Recommendations & Asks</div>
                </div>
                <div class="slide-meta">
                    Steering Committee Interventions<br>
                    Portfolio Recovery Plan
                </div>
            </div>
            
            <div class="slide-body">
                <div class="grid-2">
                    <div class="glass-card">
                        <div class="card-header" style="color: var(--green);">
                            Steering Committee Action Items
                        </div>
                        <p class="card-desc" style="font-size: 14px; margin-bottom: 12px;">
                            We request the VP to escalate the following points to the client steering committees:
                        </p>
                        <ul class="custom-list" style="font-size: 13px;">
                            <li><strong>Enforce Firm Deadlines</strong>: Hold Outokumpu to their commitment to deliver the complete master data by <strong>July 10, 2026</strong>. If missed, trigger a formal change request to extend timeline.</li>
                            <li><strong>Escalate Credential Delivery</strong>: Prompt Outokumpu IT Lead for immediate release of D&B credentials to resolve the On-Hold state on Row 144.</li>
                            <li><strong>SAP Mapping Sign-off</strong>: Enforce a 5-day review limit on TDDs with UniSan's leadership to avoid SAP development delays.</li>
                        </ul>
                    </div>
                    
                    <div class="glass-card">
                        <div class="card-header" style="color: var(--green);">
                            Internal Delivery Safeguards
                        </div>
                        <p class="card-desc" style="font-size: 14px; margin-bottom: 12px;">
                            Internal operational changes to safeguard delivery margins:
                        </p>
                        <ul class="custom-list" style="font-size: 13px;">
                            <li><strong>Standardize Integration Artifacts</strong>: Establish a predefined "SAP-to-Zycus" and "JDE-to-Zycus" field mapping package to reduce TDD cycle times by 40% in future projects.</li>
                            <li><strong>Resource Load Balancing</strong>: Temporarily reallocate functional consultants from UniSan (currently in standby during integration design) to assist with Phase 1 S2C go-live tasks at Outokumpu.</li>
                        </ul>
                    </div>
                </div>
            </div>
            
            <div class="slide-footer">
                <div class="logo">Zycus <span>Professional Services</span></div>
                <div>Slide 5 of 6</div>
            </div>
        </div>

        <!-- SLIDE 6: NEXT STEPS -->
        <div class="slide" id="slide-6">
            <div class="slide-header">
                <div class="slide-title-wrapper">
                    <div class="category-tag">Execution Plan</div>
                    <div class="slide-title">Tactical Next Steps (Immediate Actions)</div>
                </div>
                <div class="slide-meta">
                    Target Deadlines<br>
                    Next 14 Days
                </div>
            </div>
            
            <div class="slide-body">
                <div class="grid-2">
                    <div class="glass-card">
                        <div class="card-header">
                            UniSan Implementation (SAP / S2P)
                        </div>
                        <ul class="custom-list">
                            <li><strong>July 13, 2026</strong>: PM Rajat Bothra to establish daily 1-hour alignment calls with UniSan SAP team to review SAP interface mappings.</li>
                            <li><strong>July 15, 2026</strong>: Finalize and sign off on eProc SAP Purchase Order TDD (Row 184).</li>
                            <li><strong>July 17, 2026</strong>: Customer deadline to supply clean supplier bulk upload data (Row 262).</li>
                        </ul>
                    </div>
                    
                    <div class="glass-card">
                        <div class="card-header">
                            Outokumpu Project (JDE / S2P)
                        </div>
                        <ul class="custom-list">
                            <li><strong>July 10, 2026</strong>: Client deadline to provide Master data (Row 292) and Workflow details/CULT tables (Row 293).</li>
                            <li><strong>July 13, 2026</strong>: PM Aftab Hashambhai to secure D&B credentials from Outokumpu IT lead to unblock D&B App configuration.</li>
                            <li><strong>July 15, 2026</strong>: Complete JDE PO outbound & GR inbound field mappings (Row 301).</li>
                        </ul>
                    </div>
                </div>
            </div>
            
            <div class="slide-footer">
                <div class="logo">Zycus <span>Professional Services</span></div>
                <div>Slide 6 of 6</div>
            </div>
        </div>

        <!-- CONTROLS -->
        <div class="controls-container">
            <button class="nav-btn" id="prev-btn" aria-label="Previous slide">&#8592;</button>
            <div class="slide-dots" id="slide-dots">
                <span class="dot active" data-index="1"></span>
                <span class="dot" data-index="2"></span>
                <span class="dot" data-index="3"></span>
                <span class="dot" data-index="4"></span>
                <span class="dot" data-index="5"></span>
                <span class="dot" data-index="6"></span>
            </div>
            <button class="nav-btn" id="next-btn" aria-label="Next slide">&#8594;</button>
        </div>

        <div class="keyboard-hint">
            Tip: Use <strong>Left / Right Arrow</strong> keys or <strong>Spacebar</strong> to navigate.
        </div>

    </div>

    <!-- Presentation Navigation Script -->
    <script>
        const slides = document.querySelectorAll('.slide');
        const dots = document.querySelectorAll('.dot');
        const prevBtn = document.getElementById('prev-btn');
        const nextBtn = document.getElementById('next-btn');
        let currentSlide = 0;

        function showSlide(index) {{
            // Clamp index
            if (index < 0) index = 0;
            if (index >= slides.length) index = slides.length - 1;

            // Update active states
            slides.forEach((slide, i) => {{
                if (i === index) {{
                    slide.classList.add('active');
                }} else {{
                    slide.classList.remove('active');
                }}
            }});

            dots.forEach((dot, i) => {{
                if (i === index) {{
                    dot.classList.add('active');
                }} else {{
                    dot.classList.remove('active');
                }}
            }});

            currentSlide = index;
        }}

        // Event listeners for buttons
        prevBtn.addEventListener('click', () => {{
            showSlide(currentSlide - 1);
        }});

        nextBtn.addEventListener('click', () => {{
            showSlide(currentSlide + 1);
        }});

        // Dot navigation
        dots.forEach((dot, i) => {{
            dot.addEventListener('click', () => {{
                showSlide(i);
            }});
        }});

        // Keyboard listener
        document.addEventListener('keydown', (e) => {{
            if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'Enter') {{
                e.preventDefault();
                showSlide(currentSlide + 1);
            }} else if (e.key === 'ArrowLeft' || e.key === 'Backspace') {{
                e.preventDefault();
                showSlide(currentSlide - 1);
            }}
        }});
    </script>
</body>
</html>
"""
    return html_content

def generate_presentation():
    print("=" * 60)
    print("Generating Interactive Slide Presentation...")
    print("=" * 60)
    
    # Load project data
    print("Loading project plan data...")
    if not os.path.exists(PROJECT_PLAN_B) or not os.path.exists(PROJECT_PLAN_S2P):
        print("Error: Excel files missing. Please make sure they are in the project folder.")
        sys.exit(1)
        
    try:
        data_b = load_project_data(PROJECT_PLAN_B)
        data_s2p = load_project_data(PROJECT_PLAN_S2P)
        
        print("Generating presentation HTML content...")
        html_code = get_slide_html(data_b, data_s2p)
        
        # Save presentation
        output_file = os.path.join(OUTPUT_DIR, "presentation.html")
        with open(output_file, "w") as f:
            f.write(html_code)
            
        print(f"Success! Interactive HTML presentation written to: {output_file}")
        
    except Exception as e:
        print(f"Error generating presentation: {e}")
        sys.exit(1)
        
    print("=" * 60)

if __name__ == "__main__":
    generate_presentation()
