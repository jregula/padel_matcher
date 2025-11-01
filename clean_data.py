#!/usr/bin/env python3
"""
Step 1: Data Cleaning Script
Extracts gender from ticket_name column and creates a cleaned CSV with name and gender.
"""

import pandas as pd
import sys
import os


def clean_data(input_file, output_file='cleaned_players.csv'):
    """
    Clean the raw CSV data by extracting gender from ticket_name.
    
    Args:
        input_file: Path to input CSV file
        output_file: Path to output cleaned CSV file
    """
    # Read the CSV file
    try:
        df = pd.read_csv(input_file)
    except FileNotFoundError:
        print(f"Error: File '{input_file}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading CSV file: {e}")
        sys.exit(1)
    
    # Check required columns exist
    required_cols = ['name', 'ticket_name']
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        print(f"Error: Missing required columns: {missing_cols}")
        sys.exit(1)
    
    # Filter out rows with empty/invalid names
    df = df.dropna(subset=['name'])
    df = df[df['name'].str.strip() != '']
    
    # Filter out rows where ticket_name contains "waitlist" (case-insensitive)
    df = df[df['ticket_name'].notna()]
    df = df[~df['ticket_name'].str.lower().str.contains('waitlist', na=False)]
    
    # Extract gender from ticket_name
    def extract_gender(ticket_name):
        if pd.isna(ticket_name):
            return None
        ticket_lower = str(ticket_name).lower()
        if 'women' in ticket_lower:
            return 'female'
        elif 'men' in ticket_lower:
            return 'male'
        return None
    
    df['gender'] = df['ticket_name'].apply(extract_gender)
    
    # Filter out rows where gender could not be determined
    df = df[df['gender'].notna()]
    
    # Select only name and gender columns
    cleaned_df = df[['name', 'gender']].copy()
    
    # Validate: Check counts
    men_count = len(cleaned_df[cleaned_df['gender'] == 'male'])
    women_count = len(cleaned_df[cleaned_df['gender'] == 'female'])
    
    print(f"Cleaned data summary:")
    print(f"  Men: {men_count}")
    print(f"  Women: {women_count}")
    print(f"  Total: {len(cleaned_df)}")
    
    if men_count != 12 or women_count != 12:
        print(f"\nWarning: Expected 12 men and 12 women, but found {men_count} men and {women_count} women.")
        print("The script will continue, but match generation may need adjustments.")
    
    # Save cleaned CSV
    cleaned_df.to_csv(output_file, index=False)
    print(f"\nCleaned data saved to: {output_file}")
    
    return cleaned_df


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python clean_data.py <input_csv_file> [output_csv_file]")
        print("Example: python clean_data.py 'Night Padel x Tapas _ Slow Dating - Guests - 2025-11-01-11-37-56.csv'")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else 'cleaned_players.csv'
    
    clean_data(input_file, output_file)

