from app.workflows.main import run_workflow

result = await run_workflow({
            "messages": [],
            "scraped_data": {},
            "analysis_result": {},
            "template_data": {},
            "generated_content": {},
            "review_status": "",
            "checker_feedback": "",
            "revision_count": 0,
            "post_result": {},
        })
print(result["post_result"])