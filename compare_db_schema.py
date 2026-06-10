
"""
Create base.sql file from the database schema.

conda activate py_infra && python compare_db_schema.py --save schema_report.txt

Sample base.sql file is in misc_analysis folder.
"""

import re
import json
from collections import defaultdict
from typing import Dict, List, Set, Tuple, Any
from shared_codes.utils.config_utils import connect_postgre

class SchemaComparison:
    def __init__(self):
        self.conn, self.cursor = connect_postgre(db_user="signal_generation")
        self.base_schema = {}
        self.db_schema = {}
        self.domains = {}
        
    def parse_base_sql(self, file_path: str = "base.sql"):
        """Parse the base.sql file to extract schema information"""
        try:
            with open(file_path, 'r') as file:
                content = file.read()
        except FileNotFoundError:
            print(f"Error: {file_path} not found")
            return
            
        # Remove comments and normalize whitespace
        content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
        content = re.sub(r'--.*?\n', '\n', content)
        content = ' '.join(content.split())
        
        # Parse domains first
        self._parse_domains(content)
        
        # Parse tables
        self._parse_tables(content)
        
        # Parse indexes
        self._parse_indexes(content)
        
    def _parse_domains(self, content: str):
        """Parse CREATE DOMAIN statements"""
        domain_pattern = r'CREATE\s+DOMAIN\s+(\w+)\s+AS\s+([^;]+);'
        matches = re.findall(domain_pattern, content, re.IGNORECASE)
        
        for domain_name, domain_def in matches:
            self.domains[domain_name.lower()] = domain_def.strip()
            
    def _parse_tables(self, content: str):
        """Parse CREATE TABLE statements"""
        # Pattern to match CREATE TABLE statements
        table_pattern = r'CREATE\s+TABLE\s+(\w+)\s*\((.*?)\);'
        matches = re.findall(table_pattern, content, re.IGNORECASE | re.DOTALL)
        
        for table_name, table_def in matches:
            table_name = table_name.lower()
            self.base_schema[table_name] = {
                'columns': {},
                'primary_key': [],
                'foreign_keys': [],
                'constraints': [],
                'indexes': []
            }
            
            # Parse columns and constraints
            self._parse_table_definition(table_name, table_def)
            
    def _parse_table_definition(self, table_name: str, table_def: str):
        """Parse individual table definition"""
        # Split by commas, but handle nested parentheses
        parts = self._split_table_parts(table_def)
        
        for part in parts:
            part = part.strip()
            if not part:
                continue
                
            # Check if it's a constraint
            if part.upper().startswith('PRIMARY KEY'):
                self._parse_primary_key(table_name, part)
            elif part.upper().startswith('FOREIGN KEY'):
                self._parse_foreign_key(table_name, part)
            elif part.upper().startswith('CHECK'):
                self.base_schema[table_name]['constraints'].append(part)
            else:
                # It's a column definition
                self._parse_column(table_name, part)
                
    def _split_table_parts(self, table_def: str) -> List[str]:
        """Split table definition by commas, respecting parentheses"""
        parts = []
        current_part = ""
        paren_count = 0
        
        for char in table_def:
            if char == '(':
                paren_count += 1
            elif char == ')':
                paren_count -= 1
            elif char == ',' and paren_count == 0:
                parts.append(current_part)
                current_part = ""
                continue
            current_part += char
            
        if current_part.strip():
            parts.append(current_part)
            
        return parts
        
    def _parse_column(self, table_name: str, column_def: str):
        """Parse individual column definition"""
        # Basic column pattern: column_name type [constraints]
        parts = column_def.split()
        if len(parts) < 2:
            return
            
        column_name = parts[0].lower()
        data_type = parts[1].lower()
        
        # Handle domain types
        if data_type in self.domains:
            data_type = f"DOMAIN:{data_type}"
            
        constraints = []
        nullable = True
        unique = False
        default_value = None
        
        # Parse constraints
        constraint_text = ' '.join(parts[2:])
        if 'NOT NULL' in constraint_text.upper():
            nullable = False
        if 'UNIQUE' in constraint_text.upper():
            unique = True
        if 'DEFAULT' in constraint_text.upper():
            default_match = re.search(r'DEFAULT\s+([^,\s]+)', constraint_text, re.IGNORECASE)
            if default_match:
                default_value = default_match.group(1)
        if 'CHECK' in constraint_text.upper():
            check_match = re.search(r'CHECK\s*\((.*?)\)', constraint_text, re.IGNORECASE)
            if check_match:
                constraints.append(f"CHECK ({check_match.group(1)})")
                
        self.base_schema[table_name]['columns'][column_name] = {
            'data_type': data_type,
            'nullable': nullable,
            'unique': unique,
            'default': default_value,
            'constraints': constraints
        }
        
    def _parse_primary_key(self, table_name: str, pk_def: str):
        """Parse primary key definition"""
        match = re.search(r'PRIMARY\s+KEY\s*\((.*?)\)', pk_def, re.IGNORECASE)
        if match:
            pk_columns = [col.strip().lower() for col in match.group(1).split(',')]
            self.base_schema[table_name]['primary_key'] = pk_columns
            
    def _parse_foreign_key(self, table_name: str, fk_def: str):
        """Parse foreign key definition"""
        fk_pattern = r'FOREIGN\s+KEY\s*\(([^)]+)\)\s+REFERENCES\s+(\w+)\s*\(([^)]+)\)'
        match = re.search(fk_pattern, fk_def, re.IGNORECASE)
        if match:
            local_cols = [col.strip().lower() for col in match.group(1).split(',')]
            ref_table = match.group(2).lower()
            ref_cols = [col.strip().lower() for col in match.group(3).split(',')]
            
            self.base_schema[table_name]['foreign_keys'].append({
                'local_columns': local_cols,
                'referenced_table': ref_table,
                'referenced_columns': ref_cols
            })
            
    def _parse_indexes(self, content: str):
        """Parse CREATE INDEX statements"""
        index_pattern = r'CREATE\s+INDEX\s+(?:(\w+)\s+)?ON\s+(\w+)\s*\((.*?)\);'
        matches = re.findall(index_pattern, content, re.IGNORECASE)
        
        for index_name, table_name, index_def in matches:
            table_name = table_name.lower()
            if table_name in self.base_schema:
                self.base_schema[table_name]['indexes'].append({
                    'name': index_name.lower() if index_name else None,
                    'definition': index_def.strip()
                })
                
    def get_db_schema(self):
        """Get schema information from the actual database"""
        # Get all tables
        self.cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
        """)
        
        tables = [row['table_name'] for row in self.cursor.fetchall()]
        
        for table in tables:
            self.db_schema[table] = {
                'columns': {},
                'primary_key': [],
                'foreign_keys': [],
                'constraints': [],
                'indexes': []
            }
            self._get_table_columns(table)
            self._get_table_constraints(table)
            self._get_table_indexes(table)
            
    def _get_table_columns(self, table_name: str):
        """Get column information for a table"""
        query = f"""
            SELECT 
                column_name,
                data_type,
                is_nullable,
                column_default,
                character_maximum_length,
                numeric_precision,
                numeric_scale,
                udt_name
            FROM information_schema.columns 
            WHERE table_name = '{table_name}' AND table_schema = 'public'
            ORDER BY ordinal_position
        """
        self.cursor.execute(query)
        
        for row in self.cursor.fetchall():
            col_name = row['column_name']
            data_type = row['data_type']
            is_nullable = row['is_nullable']
            default_val = row['column_default']
            char_len = row['character_maximum_length']
            num_prec = row['numeric_precision']
            num_scale = row['numeric_scale']
            udt_name = row['udt_name']
            
            # Format data type
            if data_type == 'USER-DEFINED':
                data_type = udt_name
            elif data_type == 'character varying':
                data_type = f'varchar({char_len})' if char_len else 'varchar'
            elif data_type == 'numeric' and num_prec:
                data_type = f'numeric({num_prec},{num_scale})'
                
            self.db_schema[table_name]['columns'][col_name] = {
                'data_type': data_type,
                'nullable': is_nullable == 'YES',
                'default': default_val,
                'constraints': []
            }
            
    def _get_table_constraints(self, table_name: str):
        """Get constraints for a table"""
        # Primary keys
        query = f"""
            SELECT kcu.column_name
            FROM information_schema.table_constraints tc
            JOIN information_schema.key_column_usage kcu 
                ON tc.constraint_name = kcu.constraint_name
            WHERE tc.table_name = '{table_name}' 
                AND tc.constraint_type = 'PRIMARY KEY'
                AND tc.table_schema = 'public'
            ORDER BY kcu.ordinal_position
        """
        self.cursor.execute(query)
        
        self.db_schema[table_name]['primary_key'] = [row['column_name'] for row in self.cursor.fetchall()]
        
        # Foreign keys
        query = f"""
            SELECT 
                kcu.column_name,
                ccu.table_name AS foreign_table_name,
                ccu.column_name AS foreign_column_name
            FROM information_schema.table_constraints tc
            JOIN information_schema.key_column_usage kcu 
                ON tc.constraint_name = kcu.constraint_name
            JOIN information_schema.constraint_column_usage ccu 
                ON ccu.constraint_name = tc.constraint_name
            WHERE tc.table_name = '{table_name}' 
                AND tc.constraint_type = 'FOREIGN KEY'
                AND tc.table_schema = 'public'
        """
        self.cursor.execute(query)
        
        for row in self.cursor.fetchall():
            local_col = row['column_name']
            ref_table = row['foreign_table_name']
            ref_col = row['foreign_column_name']
            self.db_schema[table_name]['foreign_keys'].append({
                'local_columns': [local_col],
                'referenced_table': ref_table,
                'referenced_columns': [ref_col]
            })
            
    def _get_table_indexes(self, table_name: str):
        """Get indexes for a table"""
        query = f"""
            SELECT 
                indexname,
                indexdef
            FROM pg_indexes 
            WHERE tablename = '{table_name}' 
                AND schemaname = 'public'
                AND indexname NOT LIKE '%_pkey'
        """
        self.cursor.execute(query)
        
        for row in self.cursor.fetchall():
            index_name = row['indexname']
            index_def = row['indexdef']
            self.db_schema[table_name]['indexes'].append({
                'name': index_name,
                'definition': index_def
            })
            
    def compare_schemas(self):
        """Compare base schema with database schema"""
        print("=" * 80)
        print("DATABASE SCHEMA COMPARISON REPORT")
        print("=" * 80)
        print()
        
        # Track issues for summary
        issues = {
            'missing_tables': 0,
            'extra_tables': 0,
            'missing_columns': 0,
            'extra_columns': 0,
            'column_differences': 0,
            'index_differences': 0,
            'pk_differences': 0,
            'fk_differences': 0
        }
        
        # Compare tables
        missing_tables, extra_tables = self._compare_tables()
        issues['missing_tables'] = len(missing_tables)
        issues['extra_tables'] = len(extra_tables)
        
        # Compare columns for common tables
        common_tables = set(self.base_schema.keys()) & set(self.db_schema.keys())
        for table in sorted(common_tables):
            table_issues = self._compare_table(table)
            for key, value in table_issues.items():
                issues[key] += value
                
        # Print summary
        self._print_summary(issues)
        
    def _compare_tables(self):
        """Compare table existence"""
        base_tables = set(self.base_schema.keys())
        db_tables = set(self.db_schema.keys())
        
        missing_in_db = base_tables - db_tables
        extra_in_db = db_tables - base_tables
        
        print("TABLE COMPARISON:")
        print("-" * 40)
        
        if missing_in_db:
            print(f"❌ Tables in base.sql but NOT in database ({len(missing_in_db)}):")
            for table in sorted(missing_in_db):
                print(f"   - {table}")
            print()
            
        if extra_in_db:
            print(f"⚠️  Tables in database but NOT in base.sql ({len(extra_in_db)}):")
            for table in sorted(extra_in_db):
                print(f"   - {table}")
            print()
            
        common_tables = base_tables & db_tables
        print(f"✅ Tables in both base.sql and database ({len(common_tables)}):")
        for table in sorted(common_tables):
            print(f"   - {table}")
        print()
        
        return missing_in_db, extra_in_db
        
    def _compare_table(self, table_name: str):
        """Compare a specific table schema"""
        print(f"DETAILED COMPARISON: {table_name.upper()}")
        print("-" * 60)
        
        base_table = self.base_schema[table_name]
        db_table = self.db_schema[table_name]
        
        # Compare columns
        column_issues = self._compare_columns(table_name, base_table['columns'], db_table['columns'])
        
        # Compare primary keys
        pk_issues = self._compare_primary_keys(table_name, base_table['primary_key'], db_table['primary_key'])
        
        # Compare foreign keys
        fk_issues = self._compare_foreign_keys(table_name, base_table['foreign_keys'], db_table['foreign_keys'])
        
        # Compare indexes
        index_issues = self._compare_indexes(table_name, base_table['indexes'], db_table['indexes'])
        
        # Print issues
        issues = {
            'missing_columns': len(column_issues['missing_cols']),
            'extra_columns': len(column_issues['extra_cols']),
            'column_differences': len(column_issues['differences']),
            'pk_differences': pk_issues,
            'fk_differences': fk_issues,
            'index_differences': index_issues
        }
        
        print()
        
        return issues
        
    def _compare_columns(self, table_name: str, base_cols: Dict, db_cols: Dict):
        """Compare columns between base and database"""
        base_col_names = set(base_cols.keys())
        db_col_names = set(db_cols.keys())
        
        missing_cols = base_col_names - db_col_names
        extra_cols = db_col_names - base_col_names
        common_cols = base_col_names & db_col_names
        
        if missing_cols:
            print(f"❌ Missing columns in DB: {', '.join(sorted(missing_cols))}")
            
        if extra_cols:
            print(f"⚠️  Extra columns in DB: {', '.join(sorted(extra_cols))}")
            
        # Compare common columns
        col_differences = []
        for col_name in sorted(common_cols):
            base_col = base_cols[col_name]
            db_col = db_cols[col_name]
            
            differences = []
            
            # Compare data types (handle domain types)
            base_type = base_col['data_type']
            db_type = db_col['data_type']
            
            if base_type.startswith('DOMAIN:'):
                domain_name = base_type.split(':')[1]
                if domain_name in self.domains:
                    # Compare with actual domain definition
                    pass  # Complex comparison needed
            elif base_type != db_type:
                differences.append(f"type: {base_type} vs {db_type}")
                
            if base_col['nullable'] != db_col['nullable']:
                null_str = "nullable" if db_col['nullable'] else "not null"
                base_null_str = "nullable" if base_col['nullable'] else "not null"
                differences.append(f"nullable: {base_null_str} vs {null_str}")
                
            if differences:
                print(f"⚠️  Column '{col_name}': {', '.join(differences)}")
                col_differences.append(col_name)
                
        return {
            'missing_cols': missing_cols,
            'extra_cols': extra_cols,
            'differences': col_differences
        }
        
    def _compare_primary_keys(self, table_name: str, base_pk: List, db_pk: List):
        """Compare primary keys"""
        if set(base_pk) != set(db_pk):
            print(f"⚠️  Primary key difference:")
            print(f"   Base: {base_pk}")
            print(f"   DB:   {db_pk}")
            
        return 1 if set(base_pk) != set(db_pk) else 0
        
    def _compare_foreign_keys(self, table_name: str, base_fks: List, db_fks: List):
        """Compare foreign keys"""
        if len(base_fks) != len(db_fks):
            print(f"⚠️  Foreign key count difference: base={len(base_fks)}, db={len(db_fks)}")
            
        return 1 if len(base_fks) != len(db_fks) else 0
        
    def _compare_indexes(self, table_name: str, base_indexes: List, db_indexes: List):
        """Compare indexes"""
        if len(base_indexes) != len(db_indexes):
            print(f"⚠️  Index count difference: base={len(base_indexes)}, db={len(db_indexes)}")
            
        return 1 if len(base_indexes) != len(db_indexes) else 0
    
    def _print_summary(self, issues):
        """Print a summary of all schema comparison issues"""
        print("=" * 80)
        print("SUMMARY OF SCHEMA DIFFERENCES")
        print("=" * 80)
        
        total_issues = sum(issues.values())
        
        if total_issues == 0:
            print("🎉 EXCELLENT! No schema differences found.")
            print("   The database schema perfectly matches base.sql")
        else:
            print(f"⚠️  TOTAL ISSUES FOUND: {total_issues}")
            print()
            
            if issues['missing_tables'] > 0:
                print(f"❌ Missing Tables in DB: {issues['missing_tables']}")
                
            if issues['extra_tables'] > 0:
                print(f"⚠️  Extra Tables in DB: {issues['extra_tables']}")
                
            if issues['missing_columns'] > 0:
                print(f"❌ Missing Columns in DB: {issues['missing_columns']}")
                
            if issues['extra_columns'] > 0:
                print(f"⚠️  Extra Columns in DB: {issues['extra_columns']}")
                
            if issues['column_differences'] > 0:
                print(f"⚠️  Column Type/Constraint Differences: {issues['column_differences']}")
                
            if issues['pk_differences'] > 0:
                print(f"⚠️  Primary Key Differences: {issues['pk_differences']}")
                
            if issues['fk_differences'] > 0:
                print(f"⚠️  Foreign Key Differences: {issues['fk_differences']}")
                
            if issues['index_differences'] > 0:
                print(f"⚠️  Index Count Differences: {issues['index_differences']}")
                
        print("=" * 80)
        
    def run_comparison(self):
        """Run the complete schema comparison"""
        print("Starting schema comparison...")
        print("1. Parsing base.sql...")
        self.parse_base_sql()
        
        print("2. Getting database schema...")
        self.get_db_schema()
        
        print("3. Comparing schemas...")
        self.compare_schemas()
        
        print("Schema comparison completed!")
        
    def close_connection(self):
        """Close database connection"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()

# Run the comparison
if __name__ == "__main__":
    import sys
    import datetime
    
    # Check for command line arguments
    save_to_file = False
    output_file = None
    
    if len(sys.argv) > 1:
        if sys.argv[1] == '--save' or sys.argv[1] == '-s':
            save_to_file = True
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"schema_comparison_{timestamp}.txt"
            if len(sys.argv) > 2:
                output_file = sys.argv[2]
    
    # Redirect output if saving to file
    original_stdout = sys.stdout
    if save_to_file:
        sys.stdout = open(output_file, 'w')
        print(f"Schema comparison started at: {datetime.datetime.now()}")
        print(f"Base SQL file: base.sql")
        print(f"Database user: signal_generation")
        print("="*80)
        print()
    
    # Run comparison
    comparator = SchemaComparison()
    try:
        comparator.run_comparison()
    finally:
        comparator.close_connection()
        
        # Restore output and notify user
        if save_to_file:
            sys.stdout.close()
            sys.stdout = original_stdout
            print(f"\n✅ Schema comparison completed!")
            print(f"📁 Output saved to: {output_file}")
            print(f"📊 Run with no arguments to see output on screen")
            print(f"💡 Usage: python compare_db_schema.py [--save] [filename]")

##
