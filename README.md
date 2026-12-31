# Three Slips

Makes one parlay near 3/1, 5/1 and 10/1 every Friday, tracks late prices and settles results by itself.

## Set up once
1. Get a free key at the-odds-api.com.
2. On GitHub, open this repo: Settings > Secrets and variables > Actions > New repository secret. Name it `ODDS_API_KEY` and paste the key. Never put the key in a file.
3. Actions tab > Update slips > Run workflow > pick. The first slips appear within a minute or two.
4. On share.streamlit.io, create an app from this repo with `app.py` as the main file. It needs no key.

## Good to know
- Uses roughly 150 of the 500 free monthly credits. Visitors to the site use none.
- To change bookmakers or leagues, edit the lists at the top of `update.py`.
- Scheduled runs can start late, and GitHub may pause them after 60 days without activity in a public repo.
