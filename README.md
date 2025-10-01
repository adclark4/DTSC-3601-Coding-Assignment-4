# AJR Spotify Album Streams Dashboard

This project demonstrates a full mini data pipeline and dashboard:

1. **Collector**: Scrapes AJR’s Spotify album data from [Kworb](https://kworb.net/spotify/).
2. **Structurer**: Converts raw HTML/CSV into structured JSON records.
3. **Loader**: Loads records into a Supabase database (with `updated_at TIMESTAMPTZ`).
4. **UI**: Visualizes results in a Streamlit app (table, horizontal bar chart, donut chart).
5. **Deployment**: Runs the Streamlit app on [Modal](https://modal.com).

---

## Project Structure

```
.
├── 01_collect.py       # Scrape album data from Kworb → raw blob
├── 02_structure.py     # Convert raw blob → structured JSON
├── 03_load.py          # Load structured JSON → Supabase
├── 04_app.py           # Streamlit app (table + bar chart + donut)
├── llm_client.py       # OpenAI LLM wrapper (optional for structurer)
├── modal_app.py        # Deploy Streamlit app on Modal
├── requirements.txt    # Python dependencies
└── .env                # Environment variables (not committed!)
```

---

## Setup

1. **Clone repo**
   ```bash
   git clone https://github.com/<your-handle>/ajr-streams-dashboard.git
   cd ajr-streams-dashboard
   ```

2. **Create and activate virtualenv**
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # on Mac/Linux
   .venv\Scripts\activate      # on Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create a `.env` file** (do not commit to GitHub):
   ```ini
   # --- Supabase ---
   SUPABASE_URL=https://xxxx.supabase.co
   SUPABASE_ANON_KEY=your_anon_key
   TABLE_NAME=ajr_albums_streams

   # --- OpenAI (optional, for structurer) ---
   OPENAI_BASE_URL=https://api.openai.com/v1
   OPENAI_API_KEY=sk-xxxx
   OPENAI_DEPLOYMENT=gpt-4o
   ```

---

## Running Locally

1. **Collect → Structure → Load**
   ```bash
   python 01_collect.py
   python 02_structure.py
   python 03_load.py
   ```

2. **Run dashboard**
   ```bash
   streamlit run 04_app.py
   ```
   Open [http://localhost:8501](http://localhost:8501).

---

## Deploying with Modal

1. Authenticate once:
   ```bash
   modal token new
   ```

2. Deploy the app:
   ```bash
   modal deploy modal_app.py
   ```

3. Open the provided link (e.g.  
   `https://<your-handle>--ajr-streamlit-serve.modal.run`).

---

## Supabase Setup

Create table (SQL snippet):

```sql
create table if not exists ajr_albums_streams (
  id text primary key,
  album text not null,
  streams bigint,
  daily bigint,
  source_url text,
  extracted_at timestamptz,
  updated_at timestamptz default now()
);

alter table ajr_albums_streams enable row level security;
create policy "allow read" on ajr_albums_streams for select using (true);
create policy "allow insert" on ajr_albums_streams for insert with check (true);
create policy "allow upsert" on ajr_albums_streams for update using (true);
```

---

## Visualizations

- **Table**: Latest album streams (from Supabase).
- **Horizontal Bar Chart**: Total streams by album, descending.
- **Donut Chart**: Share of total streams by album.

---

## Notes

- `.env` must **not** be committed (contains secrets).  
- `llm_client.py` is included to demonstrate using Chat Completions if desired for structuring.  
- Data source: [Kworb – AJR Spotify Albums](https://kworb.net/spotify/artist/6s22t5Y3prQHyaHWUN1R1C_albums.html).  
