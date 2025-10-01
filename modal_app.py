# modal_app.py — Deploy the Streamlit dashboard on Modal
from modal import App, Image, Secret, web_server

app = App("ajr-streamlit")

# Build container image with dependencies and include project files
image = (
    Image.debian_slim()
    .pip_install(
        "streamlit",
        "pandas",
        "python-dotenv",
        "supabase",   # supabase-py client
        "altair",
        "plotly"
    )
    .add_local_dir(local_path=".", remote_path="/root/app")
)

# Load environment variables from .env as a Modal secret
env_secret = Secret.from_dotenv()

@app.function(image=image, secrets=[env_secret], min_containers=1, timeout=1200)
@web_server(port=8501, startup_timeout=300)
def serve():
    """Entrypoint for serving the Streamlit dashboard."""
    import os
    import subprocess
    import time

    os.environ["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
    os.chdir("/root/app")

    print("Initializing Streamlit…", flush=True)
    print("SUPABASE_URL present?", bool(os.getenv("SUPABASE_URL")), flush=True)
    print("SUPABASE_ANON_KEY present?", bool(os.getenv("SUPABASE_ANON_KEY")), flush=True)
    print("TABLE_NAME:", os.getenv("TABLE_NAME"), flush=True)

    # Start Streamlit in a non-blocking way so Modal can proxy port 8501
    subprocess.Popen(
        [
            "streamlit", "run", "04_app.py",
            "--server.address", "0.0.0.0",
            "--server.port", "8501",
            "--server.headless", "true",
        ],
        stdout=None,
        stderr=None,
        close_fds=True,
    )

    # Short pause ensures Streamlit has time to bind the port
    time.sleep(1)
    print("Streamlit process started. Modal will proxy port 8501.", flush=True)
