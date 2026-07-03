# Database Schema Comparison Tool

This tool compares the database schema defined in `base.sql` with the actual database schema to identify differences.

## Features

- ✅ **Table Comparison**: Identifies missing/extra tables
- ✅ **Column Analysis**: Detects column differences (types, constraints, nullability)
- ✅ **Primary Key Validation**: Compares primary key definitions
- ✅ **Foreign Key Checking**: Validates foreign key relationships
- ✅ **Index Comparison**: Identifies index count differences
- ✅ **Summary Report**: Provides a comprehensive overview of all differences
- ✅ **File Output**: Option to save results to a file

## Usage

### View output on screen
```bash
conda activate py_infra
python compare_db_schema.py
```

### Save output to file
```bash
# Auto-generated filename with timestamp
python compare_db_schema.py --save

# Custom filename
python compare_db_schema.py --save my_schema_report.txt
```

## Output Explanation

### 🎉 Perfect Match
If you see "EXCELLENT! No schema differences found", your database schema perfectly matches `base.sql`.

### ⚠️ Issues Found
The tool categorizes differences as:

- **❌ Missing Tables/Columns**: Items in `base.sql` but not in database
- **⚠️ Extra Items**: Items in database but not in `base.sql` 
- **⚠️ Type Differences**: Column data types that don't match
- **⚠️ Constraint Differences**: Nullability, defaults, or other constraints that differ
- **⚠️ Index Differences**: Different number of indexes between base and database

## Common Differences

### Data Types
- `double` (base.sql) vs `double precision` (PostgreSQL) - These are equivalent
- `timestamptz` (base.sql) vs `timestamp with time zone` (PostgreSQL) - These are equivalent
- `int` (base.sql) vs `integer` (PostgreSQL) - These are equivalent
- `bigserial` (base.sql) vs `bigint` (PostgreSQL) - These are equivalent for auto-increment columns

### Most differences are cosmetic due to PostgreSQL's internal type representation.

## Requirements

- Python environment with required dependencies
- Access to the database via `signal_generation` user
- `base.sql` file in the same directory

## Files

- `compare_db_schema.py` - Main comparison script
- `base.sql` - Master schema definition file
- Output files (when using --save option)

## Troubleshooting

1. **Connection Issues**: Ensure you're using the correct conda environment (`py_infra`)
2. **Missing base.sql**: Make sure `base.sql` is in the same directory
3. **Database Access**: Verify the `signal_generation` user has proper permissions

## Example Output

```
================================================================================
DATABASE SCHEMA COMPARISON REPORT
================================================================================

TABLE COMPARISON:
----------------------------------------
❌ Tables in base.sql but NOT in database (1):
   - pnl_report

✅ Tables in both base.sql and database (18):
   - backtest_signals
   - child_id_info
   [... more tables ...]

================================================================================
SUMMARY OF SCHEMA DIFFERENCES
================================================================================
⚠️  TOTAL ISSUES FOUND: 71

❌ Missing Tables in DB: 1
❌ Missing Columns in DB: 3
⚠️  Column Type/Constraint Differences: 58
⚠️  Index Count Differences: 9
================================================================================
``` 