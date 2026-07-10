import os
import sys
from parser import load_project_data
from agent import ProjectHealthAgent
from config import PROJECT_PLAN_B, PROJECT_PLAN_S2P, OUTPUT_DIR, REFERENCE_TODAY

def load_methodology():
    """
    Loads the RAG methodology document to pass as context to the LLM agent.
    """
    methodology_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rag_methodology.md")
    if os.path.exists(methodology_path):
        with open(methodology_path, 'r') as f:
            return f.read()
    return ""

def run_analysis_for_all():
    print("=" * 60)
    print(f"Starting Project Health Reporting Agent run (Ref Date: {REFERENCE_TODAY})")
    print("=" * 60)
    
    # Load methodology
    print("Loading RAG methodology rules...")
    methodology_content = load_methodology()
    
    # Initialize Agent
    try:
        agent = ProjectHealthAgent()
    except Exception as e:
        print(f"Error initializing agent: {e}")
        print("Please ensure your GEMINI_API_KEY is configured in the local .env file.")
        sys.exit(1)
        
    projects = [
        {"name": "UniSan S2P Implementation", "file": PROJECT_PLAN_B, "slug": "unisan"},
        {"name": "Outokumpu S2P Project", "file": PROJECT_PLAN_S2P, "slug": "outokumpu"}
    ]
    
    for proj in projects:
        print(f"\nProcessing project: {proj['name']} ({os.path.basename(proj['file'])})...")
        if not os.path.exists(proj['file']):
            print(f"Error: Project file not found at {proj['file']}")
            continue
            
        try:
            print("  1. Parsing Smartsheet project plan sheets...")
            data = load_project_data(proj['file'])
            
            print("  2. Invoking Gemini Agent to analyze health and draft report...")
            report = agent.generate_health_report(data, methodology_content)
            
            # Save report
            output_file = os.path.join(OUTPUT_DIR, f"weekly_report_{proj['slug']}.md")
            with open(output_file, 'w') as f:
                f.write(report)
                
            print(f"  3. Success! Weekly report written to: {output_file}")
            
        except Exception as e:
            print(f"  Error processing project {proj['name']}: {e}")
            
    print("\n" + "=" * 60)
    print("Project Health Reporting Agent run completed!")
    print("=" * 60)

if __name__ == "__main__":
    run_analysis_for_all()
