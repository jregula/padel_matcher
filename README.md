# Padel Match Generator

A Python script suite for generating padel tournament matches from CSV player data.

## Overview

This tool consists of three main scripts:
1. **clean_data.py** - Cleans raw CSV data and extracts gender from ticket names
2. **padel_matcher.py** - Generates 6 rounds of matches for 5 courts
3. **test_partners.py** - Validates partner repeat patterns

## Requirements

- Python 3.6+
- pandas (install with `pip install -r requirements.txt`)

## Usage

### Step 1: Clean the Data

```bash
python clean_data.py <input_csv_file> [output_csv_file]
```

Example:
```bash
python clean_data.py "Night Padel x Tapas _ Slow Dating - Guests - 2025-11-01-11-37-56.csv" cleaned_players.csv
```

This script:
- Filters out rows with empty names
- Removes waitlist entries
- Extracts gender from `ticket_name` column (contains "women" → female, contains "men" → male)
- Outputs a cleaned CSV with `name` and `gender` columns

### Step 2: Generate Matches

```bash
python padel_matcher.py <cleaned_players_csv> [output_matches_csv]
```

Example:
```bash
python padel_matcher.py cleaned_players.csv matches.csv
```

This script:
- Generates 6 rounds of matches
- Each round has 5 courts
- Each court has 2 teams (4 players total: 2 men, 2 women)
- Each team consists of 1 man and 1 woman
- Minimizes partner repeats across rounds
- Prints matches to console and exports to CSV

### Step 3: Test and Validate

The `test_partners.py` script provides comprehensive validation of your matches and cleaned data.

#### Test Partner Repeats

```bash
python test_partners.py <matches_csv> [players_csv]
```

Example:
```bash
python test_partners.py matches.csv
python test_partners.py matches.csv cleaned_players.csv  # Also test consecutive rests
```

This analyzes:
- Repeated partnerships across rounds
- Participation statistics per player
- Unique partners per player
- Consecutive rest periods (if players CSV provided)

#### Test Consecutive Rests

```bash
python test_partners.py --test-rests <matches_csv> <players_csv>
```

Example:
```bash
python test_partners.py --test-rests matches.csv cleaned_players.csv
```

This ensures:
- No player rests (sits out) for two consecutive rounds
- Fair rotation of players across all rounds

#### Test Cleaned Data

```bash
python test_partners.py --test-cleaned <cleaned_players_csv> [original_csv]
```

Example:
```bash
python test_partners.py --test-cleaned cleaned_players.csv
python test_partners.py --test-cleaned cleaned_players.csv "original_file.csv"
```

This validates:
- No empty names
- Valid gender values (male/female only)
- No duplicate entries
- Waitlist entries are excluded (if original CSV provided)
- Player count expectations (12 men, 12 women)

## Output Format

The matches CSV contains the following columns:
- `round`: Round number (1-6)
- `court`: Court number (1-5)
- `team1_player1`: First player of team 1
- `team1_player2`: Second player of team 1
- `team2_player1`: First player of team 2
- `team2_player2`: Second player of team 2

## Testing

The test suite validates several important aspects of the match generation:

### What Gets Tested

1. **Partner Repeats**: Ensures players are paired with different partners across rounds
2. **Consecutive Rests**: Prevents any player from sitting out two rounds in a row
3. **Data Quality**: Validates cleaned data integrity and excludes waitlist entries

### Running All Tests

To run all tests at once:

```bash
# Test everything: partner repeats + consecutive rests
python test_partners.py matches.csv cleaned_players.csv

# Test cleaned data separately
python test_partners.py --test-cleaned cleaned_players.csv "original_file.csv"
```

### Test Exit Codes

- `0` - All tests passed
- `1` - One or more tests failed (check output for details)

## Notes

- Each round accommodates 20 players (10 men, 10 women)
- With 12 men and 12 women total, 2 players of each gender sit out each round
- The algorithm uses rotation to ensure fair participation
- Partner repeats are minimized using an optimization algorithm (tries 200+ configurations per round)
- The algorithm prevents consecutive rest periods through rotation logic

