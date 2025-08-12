import requests
import pandas as pd

def get_current_players():
    # Get all current NHL roster players (active as of today)
    url = "https://statsapi.web.nhl.com/api/v1/teams?expand=team.roster"
    teams = requests.get(url).json()['teams']
    player_ids = []
    for team in teams:
        for player in team['roster']['roster']:
            player_ids.append(player['person']['id'])
    return list(set(player_ids))

def get_player_stats(player_id, season):
    # Fetch season stats for a player
    url = f"https://statsapi.web.nhl.com/api/v1/people/{player_id}/stats?stats=statsSingleSeason&season={season}"
    r = requests.get(url).json()
    stats = r.get('stats', [{}])[0].get('splits', [])
    if stats:
        data = stats[0]['stat']
        data['player_id'] = player_id
        data['season'] = season
        return data
    return None

def fetch_all_stats(years=5):
    player_ids = get_current_players()
    seasons = []
    current_year = pd.Timestamp.now().year
    # NHL season format: "YYYYYYYYYY" (e.g., 20202021)
    for i in range(years):
        start = current_year - i - 1
        seasons.append(f"{start}{start+1}")
    all_stats = []
    for pid in player_ids:
        for season in seasons:
            stats = get_player_stats(pid, season)
            if stats:
                all_stats.append(stats)
    return pd.DataFrame(all_stats)

if __name__ == "__main__":
    df = fetch_all_stats(years=5)
    df.to_csv("nhl_player_stats_5yrs.csv", index=False)
    print(df.head())