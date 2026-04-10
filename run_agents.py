import os
import json
import logging
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("agent_system")

from agents import run_triage, run_log_analysis, run_reproduction_agent, run_repro_critic, run_fix_planner

def main():
    load_dotenv()
    if not os.environ.get("GROQ_API_KEY"):
        logger.warning("GROQ_API_KEY not found. Ensure your .env is loaded.")
    
    repo_path = os.path.join(os.path.dirname(__file__), "mini_repo")
    
    # 1. Parse Inputs
    logger.info("Parsing inputs...")
    with open(os.path.join(repo_path, "bug_report.json"), "r") as f:
        bug_report = f.read()
    with open(os.path.join(repo_path, "logs.txt"), "r") as f:
        logs = f.read()
        
    # 2. Triage
    triage_data = run_triage(bug_report)
    
    # 3. Log Analysis
    log_analysis = run_log_analysis(logs, triage_data)
    
    # 4. Reproduction Loop (Max 3 tries)
    max_tries = 3
    repro_success = False
    repro_result = None
    
    for attempt in range(max_tries):
        logger.info(f"--- Repro Attempt {attempt+1}/{max_tries} ---")
        repro_result = run_reproduction_agent(bug_report, log_analysis, repo_path)
        
        # Critic Agent Review
        critic_result = run_repro_critic(repro_result, log_analysis)
        
        if critic_result['approved']:
            logger.info("Critic approved the reproduction!")
            repro_success = True
            break
        else:
            logger.warning(f"Critic rejected reproduction. Reason: {critic_result['critique']}")
            
    if not repro_success:
        logger.error("Failed to reproduce the bug after max attempts. Proceeding with theoretical fix.")
    
    # 5. Fix planner
    fix_plan = run_fix_planner(triage_data, log_analysis, repro_result, repo_path)
    
    # 6. Generate Structural Output
    output = {
        "bug_summary": {
            "symptoms": triage_data["symptoms"],
            "expected_behavior": triage_data["expected_behavior"],
            "actual_behavior": triage_data["actual_behavior"],
            "environment": triage_data["environment_details"]
        },
        "evidence": log_analysis,
        "repro_steps_and_artifact": {
            "repro_script_path": repro_result['repro_script_path'] if repro_result else None,
            "success": repro_success,
            "stderr_snippet": repro_result['stderr'][:500] if repro_result else ""
        },
        "root_cause_hypothesis": fix_plan['root_cause_hypothesis'],
        "patch_plan": fix_plan['patch_plan'],
        "validation_plan": fix_plan['validation_plan'],
        "open_questions": fix_plan['open_questions']
    }
    
    output_path = os.path.join(os.path.dirname(__file__), "output.json")
    with open(output_path, "w") as f:
        json.dump(output, f, indent=2)
        
    logger.info(f"Process complete. Final output saved to {output_path}")

if __name__ == "__main__":
    main()
