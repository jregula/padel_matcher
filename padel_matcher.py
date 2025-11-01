#!/usr/bin/env python3
"""
Step 2: Padel Match Generator
Generates 6 rounds of padel matches for 5 courts, minimizing repeat partnerships.
"""

import pandas as pd
import sys
import random
from collections import defaultdict


def read_players(csv_file):
    """
    Read cleaned CSV and separate into men and women lists.
    
    Args:
        csv_file: Path to cleaned CSV file with name and gender columns
        
    Returns:
        tuple: (men_list, women_list)
    """
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"Error: File '{csv_file}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading CSV file: {e}")
        sys.exit(1)
    
    # Validate columns
    if 'name' not in df.columns or 'gender' not in df.columns:
        print("Error: CSV must have 'name' and 'gender' columns")
        sys.exit(1)
    
    # Separate by gender
    men = df[df['gender'] == 'male']['name'].tolist()
    women = df[df['gender'] == 'female']['name'].tolist()
    
    if len(men) != 12 or len(women) != 12:
        print(f"Warning: Expected 12 men and 12 women, but found {len(men)} men and {len(women)} women.")
        print("Match generation may not work optimally.")
    
    return men, women


def generate_matches(men, women, num_rounds=6, num_courts=5):
    """
    Generate matches for specified number of rounds and courts.
    
    Args:
        men: List of male player names
        women: List of female player names
        num_rounds: Number of rounds to generate
        num_courts: Number of courts available
        
    Returns:
        list: List of dictionaries containing match information
    """
    # Track partnerships (man-woman pairs)
    partnership_history = defaultdict(int)
    
    # Track participation counts for rotation
    participation_count = defaultdict(int)
    
    # Store all matches
    all_matches = []
    
    # For rotation: track which players have sat out
    men_sitout_count = defaultdict(int)
    women_sitout_count = defaultdict(int)
    
    for round_num in range(1, num_rounds + 1):
        # Select 10 men and 10 women for this round (2 of each sit out)
        # Use rotation to ensure fair distribution
        men_sorted = sorted(men, key=lambda x: (participation_count[x], men_sitout_count[x]))
        women_sorted = sorted(women, key=lambda x: (participation_count[x], women_sitout_count[x]))
        
        playing_men = men_sorted[:10]
        sitting_men = men_sorted[10:]
        playing_women = women_sorted[:10]
        sitting_women = women_sorted[10:]
        
        # Update sitout counts
        for man in sitting_men:
            men_sitout_count[man] += 1
        for woman in sitting_women:
            women_sitout_count[woman] += 1
        
        # Update participation counts
        for man in playing_men:
            participation_count[man] += 1
        for woman in playing_women:
            participation_count[woman] += 1
        
        # Find optimal assignment for this round to minimize repeats
        # Try multiple random assignments and pick the best one
        best_round_matches = None
        min_total_repeats = float('inf')
        
        # Try several random assignments to find a good solution
        # Increased attempts for better results
        for attempt in range(200):  # Try 200 different assignments
            # Shuffle players for this attempt
            shuffled_men = playing_men.copy()
            shuffled_women = playing_women.copy()
            random.shuffle(shuffled_men)
            random.shuffle(shuffled_women)
            
            # Assign to courts: each court needs 2 men and 2 women
            court_assignments = []
            for court in range(1, num_courts + 1):
                court_men = shuffled_men[(court-1)*2:court*2]
                court_women = shuffled_women[(court-1)*2:court*2]
                court_assignments.append((court, court_men, court_women))
            
            # For each court, try both team combinations and pick the best
            round_matches = []
            total_repeats = 0
            
            for court_num, court_men, court_women in court_assignments:
                # Option 1: (man1, woman1) vs (man2, woman2)
                team1a = (court_men[0], court_women[0])
                team2a = (court_men[1], court_women[1])
                repeats1 = partnership_history[team1a] + partnership_history[team2a]
                
                # Option 2: (man1, woman2) vs (man2, woman1)
                team1b = (court_men[0], court_women[1])
                team2b = (court_men[1], court_women[0])
                repeats2 = partnership_history[team1b] + partnership_history[team2b]
                
                # Choose the pairing with fewer repeats
                if repeats1 <= repeats2:
                    team1, team2 = team1a, team2a
                    total_repeats += repeats1
                else:
                    team1, team2 = team1b, team2b
                    total_repeats += repeats2
                
                round_matches.append({
                    'round': round_num,
                    'court': court_num,
                    'team1': team1,
                    'team2': team2
                })
            
            # If this is better, save it
            if total_repeats < min_total_repeats:
                min_total_repeats = total_repeats
                best_round_matches = round_matches
                
                # Early exit if we found a perfect solution (no repeats for this round)
                if total_repeats == 0:
                    break
        
        # Commit the best assignment for this round
        for match in best_round_matches:
            team1 = match['team1']
            team2 = match['team2']
            
            # Record partnerships
            partnership_history[team1] += 1
            partnership_history[team2] += 1
            
            # Store match
            all_matches.append({
                'round': round_num,
                'court': match['court'],
                'team1_player1': team1[0],
                'team1_player2': team1[1],
                'team2_player1': team2[0],
                'team2_player2': team2[1]
            })
    
    return all_matches


def print_matches(matches):
    """
    Print matches in a human-readable format.
    
    Args:
        matches: List of match dictionaries
    """
    rounds = {}
    for match in matches:
        round_num = match['round']
        if round_num not in rounds:
            rounds[round_num] = []
        rounds[round_num].append(match)
    
    for round_num in sorted(rounds.keys()):
        print(f"\n{'='*80}")
        print(f"ROUND {round_num}")
        print(f"{'='*80}")
        
        round_matches = rounds[round_num]
        for match in sorted(round_matches, key=lambda x: x['court']):
            print(f"\nCourt {match['court']}:")
            print(f"  Team 1: {match['team1_player1']} & {match['team1_player2']}")
            print(f"  Team 2: {match['team2_player1']} & {match['team2_player2']}")


def export_to_csv(matches, output_file='matches.csv'):
    """
    Export matches to CSV file.
    
    Args:
        matches: List of match dictionaries
        output_file: Output CSV file path
    """
    df = pd.DataFrame(matches)
    df.to_csv(output_file, index=False)
    print(f"\nMatches exported to: {output_file}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python padel_matcher.py <cleaned_players_csv> [output_csv_file]")
        print("Example: python padel_matcher.py cleaned_players.csv")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else 'matches.csv'
    
    # Read players
    men, women = read_players(input_file)
    
    print(f"Loaded {len(men)} men and {len(women)} women")
    
    # Generate matches
    matches = generate_matches(men, women, num_rounds=6, num_courts=5)
    
    # Print to console
    print_matches(matches)
    
    # Export to CSV
    export_to_csv(matches, output_file)


if __name__ == '__main__':
    main()

