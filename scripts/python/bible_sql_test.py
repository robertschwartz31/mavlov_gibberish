# Required modules
import os
import pandas as pd
import re
import sqlite3 as sql

chunk_number = 5
db_path = 'sqlite'
bible_define_path = 'scripts/sql/factbiblequintuple.sql'
bible_insert_path = 'scripts/sql/bible_text_insert.sql'
bible_path = 'training_text/the_bible'
book_extract = [re.sub(r'^.*(\[[0-9]+\].*)$', r'\g<1>', x[0]) for x in os.walk(bible_path)]

# Creates a valid connection and creates 
# a relevant table to the database if it
# does not exist.
conn = sql.connect(db_path + '/' + 'the_bible.db')
cursor = conn.cursor()

cursor.execute("select x.* from factbiblequintuple x where 1=1 and firstword = 'In' and secondword = 'the' and thirdword = 'beginning'")
test = cursor.fetchall()
print(test)

test2 = cursor.execute('select sum(1) from factbiblequintuple x where 1=1;')
test2 = cursor.fetchall()
print(test2)

# Closes the SQL Connection
conn.close()