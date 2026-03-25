from schemas.prompt_models import VersionSummary

def get_summary(v, api_response):
    r = api_response["response"]
    latency = api_response["latency"]
    return VersionSummary(
        id=v.id,
        version=v.version,
        response=r.text if r else "No runs",
        latency=float(latency) if r else 0.0,
        model=r.model_version if r else "N/A",
        token_consumed=str((r.usage_metadata.total_token_count)) if r else "0"
    )
