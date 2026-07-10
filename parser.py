import pandas as pd
import numpy as np
import os
import re

def parse_variance(val):
    """
    Parses Smartsheet variance strings like '-8d', '15d', or numerical values into integer days.
    Negative values in Smartsheet indicate slippage/delay.
    """
    if pd.isna(val):
        return 0
    if isinstance(val, (int, float)):
        return int(val)
    
    val_str = str(val).strip().lower()
    if val_str == '#unparseable' or val_str == 'nan' or val_str == '':
        return 0
        
    # Extract numbers and signs (e.g., -8d -> -8)
    match = re.search(r'(-?\d+)', val_str)
    if match:
        return int(match.group(1))
    return 0

def clean_date(val):
    """
    Cleans and parses date values, handling unparseable formats gracefully.
    """
    if pd.isna(val):
        return None
    val_str = str(val).strip()
    if val_str.lower() in ['#unparseable', 'nan', '']:
        return None
    try:
        return pd.to_datetime(val_str).strftime('%Y-%m-%d')
    except:
        return None

def clean_percentage(val):
    """
    Parses percentage strings or numbers to floats.
    """
    if pd.isna(val):
        return 0.0
    if isinstance(val, (int, float)):
        return float(val)
    val_str = str(val).strip().replace('%', '')
    try:
        val_float = float(val_str)
        if val_float > 1.0:
            val_float = val_float / 100.0
        return val_float
    except:
        return 0.0

def read_summary_sheet(file_path):
    """
    Parses the Summary worksheet of the project plan.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
        
    df = pd.read_excel(file_path, sheet_name='Summary')
    summary = {}
    
    # We expect columns to be key-value pairs (e.g., Column 1 is key, Column 2 is value)
    # Let's clean the keys and values
    for _, row in df.iterrows():
        key = str(row.iloc[0]).strip() if pd.notna(row.iloc[0]) else None
        val = row.iloc[1] if len(row) > 1 and pd.notna(row.iloc[1]) else None
        
        if not key:
            continue
            
        key_clean = key.lower().replace("'", "").replace(" ", "_").replace("%", "pct").replace("today`s_date", "todays_date")
        
        # Format values nicely
        if key_clean in ['project_start_date', 'project_end_date', 'todays_date', 'target_start_date', 'target_end_date']:
            val = clean_date(val)
        elif key_clean in ['pct_complete', 'percentage_complete']:
            val = clean_percentage(val)
        elif key_clean in ['not_started', 'in_progress', 'completed', 'on_hold', 'duration']:
            try:
                val = int(val)
            except:
                pass
        elif isinstance(val, str):
            val = val.strip()
            
        summary[key_clean] = val
        
    return summary

def read_comments_sheet(file_path):
    """
    Parses the Comments worksheet and maps row identifiers (e.g., 'Row 292') to list of comments.
    """
    if not os.path.exists(file_path):
        return {}
        
    try:
        # Check if sheet exists
        xls = pd.ExcelFile(file_path)
        if 'Comments' not in xls.sheet_names:
            return {}
            
        df = pd.read_excel(file_path, sheet_name='Comments')
        if df.empty:
            return {}
            
        # The comments sheet columns in S2P Project:
        # ['Row 292', 'As per scheduled agenda we have coverd all sessions', 'Sarika Arthmwar', '06/26/26 2:25 PM']
        # The first row of the sheet was treated as headers by pandas. Let's reconstruct the data
        comments = []
        
        # Add the header row itself as a comment
        if len(df.columns) >= 2:
            row_id = str(df.columns[0]).strip()
            comment_text = str(df.columns[1]).strip()
            author = str(df.columns[2]).strip() if len(df.columns) > 2 else "Unknown"
            timestamp = str(df.columns[3]).strip() if len(df.columns) > 3 else "Unknown"
            
            if row_id.lower().startswith('row'):
                comments.append({
                    "row_str": row_id,
                    "comment": comment_text,
                    "author": author,
                    "timestamp": timestamp
                })
                
        # Add subsequent rows
        for _, row in df.iterrows():
            if len(row) < 2:
                continue
            row_id = str(row.iloc[0]).strip() if pd.notna(row.iloc[0]) else None
            comment_text = str(row.iloc[1]).strip() if pd.notna(row.iloc[1]) else None
            author = str(row.iloc[2]).strip() if len(row) > 2 and pd.notna(row.iloc[2]) else "Unknown"
            timestamp = str(row.iloc[3]).strip() if len(row) > 3 and pd.notna(row.iloc[3]) else "Unknown"
            
            if row_id and comment_text and row_id.lower().startswith('row'):
                comments.append({
                    "row_str": row_id,
                    "comment": comment_text,
                    "author": author,
                    "timestamp": timestamp
                })
                
        # Group by pandas row index
        comments_map = {}
        for c in comments:
            match = re.search(r'(\d+)', c['row_str'])
            if match:
                idx = int(match.group(1))
                if idx not in comments_map:
                    comments_map[idx] = []
                comments_map[idx].append({
                    "comment": c['comment'],
                    "author": c['author'],
                    "timestamp": c['timestamp']
                })
                
        return comments_map
    except Exception as e:
        print(f"Warning: Could not parse Comments sheet in {file_path}: {e}")
        return {}

def read_project_plan_sheet(file_path, sheet_name, comments_map):
    """
    Parses the main project plan worksheet and cleans row structures.
    """
    df = pd.read_excel(file_path, sheet_name=sheet_name)
    tasks = []
    
    # We clean up key headers
    headers = [str(c).strip() for c in df.columns]
    
    # Map headers to canonical names
    canonical_mapping = {
        'Task Name': 'task_name',
        'Status': 'status',
        'Schedule Health': 'schedule_health',
        'RAG': 'rag',
        'Variance': 'variance',
        'Variance2': 'variance2',
        '% Complete': 'pct_complete',
        'Start Date': 'start_date',
        'End Date': 'end_date',
        'At Risk?': 'at_risk',
        'On Hold?': 'on_hold',
        'Critical ?': 'critical',
        'Ancestors': 'ancestors',
        'Level': 'level',
        'Phase/Milestone': 'phase_milestone',
        'Assigned To': 'assigned_to',
        'Owner': 'owner',
        'Status Comment': 'status_comment',
        'Area': 'area'
    }
    
    # Find columns index mapping
    col_mapping = {}
    for h in headers:
        for orig, canonical in canonical_mapping.items():
            if h.lower() == orig.lower():
                col_mapping[canonical] = headers.index(h)
                break
                
    for idx, row in df.iterrows():
        # Get values using mapped indexes
        task = {
            'pandas_row_index': idx,
            'excel_row_number': idx + 2 # Header is row 1, data starts at row 2
        }
        
        for canonical, col_idx in col_mapping.items():
            val = row.iloc[col_idx]
            task[canonical] = val
            
        # Ensure standard fields are populated and cleaned
        task['task_name'] = str(task.get('task_name', '')).strip()
        if task['task_name'] == 'nan' or not task['task_name']:
            continue # Skip blank rows
            
        task['status'] = str(task.get('status', 'Not Started')).strip()
        
        # Schedule Health defaults
        health_val = task.get('schedule_health')
        if pd.isna(health_val) or str(health_val).strip() == '':
            # Try rag column
            health_val = task.get('rag')
        if pd.isna(health_val) or str(health_val).strip() == '':
            health_val = 'Green'
        task['schedule_health'] = str(health_val).strip()
        
        # Variance
        var_val = task.get('variance')
        if pd.isna(var_val) or str(var_val).strip().lower() == '#unparseable':
            # Try variance2
            var_val = task.get('variance2', 0)
        task['variance_days'] = parse_variance(var_val)
        
        # Dates
        task['start_date'] = clean_date(task.get('start_date'))
        task['end_date'] = clean_date(task.get('end_date'))
        
        # Pct Complete
        task['pct_complete'] = clean_percentage(task.get('pct_complete'))
        
        # Flags
        task['critical'] = True if str(task.get('critical', '')).strip() in ['1', '1.0', 'True', 'true'] else False
        task['at_risk'] = True if str(task.get('at_risk', '')).strip() in ['1', '1.0', 'True', 'true', 'Yes', 'yes'] else False
        task['on_hold'] = True if str(task.get('on_hold', '')).strip() in ['1', '1.0', 'True', 'true', 'Yes', 'yes'] or task['status'] == 'On Hold' else False
        
        # Ancestors & Level
        # Ancestors is usually integer string, e.g. "0" or "0,1,2" (parent, grandparent, etc) or simple levels
        ancestors_val = task.get('ancestors')
        if pd.isna(ancestors_val):
            task['level'] = int(task.get('level', 0))
        else:
            # count commas to estimate depth, or use integer
            try:
                ancestors_str = str(ancestors_val)
                if ',' in ancestors_str:
                    task['level'] = len(ancestors_str.split(','))
                else:
                    task['level'] = int(float(ancestors_str))
            except:
                task['level'] = 0
                
        # Attach comments
        task['comments'] = comments_map.get(idx, [])
        
        tasks.append(task)
        
    return tasks

def load_project_data(file_path):
    """
    Main loader function that parses all worksheets and returns consolidated data.
    """
    summary = read_summary_sheet(file_path)
    comments_map = read_comments_sheet(file_path)
    
    # Get sheet names to find the main plan sheet
    xls = pd.ExcelFile(file_path)
    main_sheet = None
    for name in xls.sheet_names:
        if name != 'Comments' and name != 'Summary':
            main_sheet = name
            break
            
    if not main_sheet:
        raise ValueError(f"Could not find project plan sheet in {file_path}")
        
    tasks = read_project_plan_sheet(file_path, main_sheet, comments_map)
    
    return {
        "file_name": os.path.basename(file_path),
        "project_name": summary.get("project_name") or main_sheet,
        "summary": summary,
        "tasks": tasks
    }
