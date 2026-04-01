# multi agents pipeline

from base_agent import Agent, AgentMessage

class DataExtractorAgent(Agent):
    """
    Agent 1: Extract raw facts from messy input.
    Focused, deterministic, uses low temperature.
    """
    name = "extractor"
    model = "claude-haiku-4-5" # cheap — just extraction
    system_prompt = """
    Your job is to extract key engineering metrics from given input data.
    Return a structured summary with:
    - Services and their error rates
    - Recent deployments (service, version, time, outcome)
    - Incidents (id, severity, duration, root cause)
    - Performance metrics (p99 latency, throughput)

    Be precise. Only include facts explicitly stated. No interpretation.
    Use markdown tables where appropriate.
    """.strip()

class AnalystAgent(Agent):
    """
    Agent 2: Interpret the extracted data, find patterns and risks.
    Needs reasoning ability — use Sonnet.
    """
    name = "analyst"
    model = "claude-sonnet-4-6"

    system_prompt = """
    You are a senior engineering analyst. Given extracted metrics data,
    identify:
    1. Critical risks (services at risk, patterns of failure)
    2. Trends (improving vs degrading over time)
    3. Correlations (deploys correlating with incidents)
    4. Root causes where evident

    Be analytical. Prioritize by business impact.
    Format as: ## Risks | ## Trends | ## Correlations | ## Recommendations
    """.strip()

class ReportWriterAgent(Agent):
    """
    Agent 3: Turn analysis into an executive report.
    Needs good writing( could use Sonnet).
    """
    name = "writer"
    model = "claude-haiku-4-5"

    system_prompt = """
    You are a technical writer producing an executive engineering report.
    Transform the analysis into a clear, concise report for engineering leadership.

    Structure:
    # Engineering Health Report — [current week]
    ## Executive Summary (3 sentences max)
    ## Service Health (table: service, status, trend)
    ## Key Incidents (what happened, impact, resolution)
    ## Action Items (prioritized, with owners)
    ## Metrics Appendix

    Tone: direct, data-driven, no jargon. Audience: VPs and directors.
    """.strip()

async def run_pipeline(raw_data: str)-> dict:
    """
    Run all 3 agents sequentially. Each agent's output feeds the next.
    """

    extractor = DataExtractorAgent()
    analyst = AnalystAgent()
    writer = ReportWriterAgent()

    print("Pipeline starting")

    # Step 1: Extract data
    print(" [1/3] Extracting data...")
    extracted = await extractor.run(AgentMessage(content=raw_data))

    # Step 2: Analyze data
    print(" [2/3] Analyzing data...")
    analysis = await analyst.run(AgentMessage(content=extracted.content))

    # Step 3: Write report
    print(" [3/3] Writing report...")
    report = await writer.run(AgentMessage(content=analysis.content))

    total_tokens = sum(
        msg.metadata.get("input_tokens", 0) + msg.metadata.get("output_tokens", 0)
        for msg in [extracted, analysis, report]
    )
    print(f"Pipeline complete. Total tokens used: {total_tokens}")

    return {
        "report": report.content,
        "analysis": analysis.content,
        "extracted": extracted.content,
        "total_tokens": total_tokens,
    }