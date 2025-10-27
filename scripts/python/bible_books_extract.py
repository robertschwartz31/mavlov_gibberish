# Required modules
import os
import pandas as pd
import re
import sqlite3 as sql

db_path = 'sqlite/the_bible.db'
book_define_path = 'scripts/sql/dimbook.sql'
bible_path = 'training_text/the_bible'
book_insert_path = 'scripts/sql/bible_book_insert.sql'
book_extract = [re.sub(r'^.*(\[[0-9]+\].*)$', r'\g<1>', x[0]) for x in os.walk(bible_path)]

with open(book_insert_path) as sql_txt:
    book_insert_sql = sql_txt.read()

with open(book_define_path) as sql_txt:
    book_define_sql = sql_txt.read()

print("Determining Books to Read...")
revised_list = []

for i in range(len(book_extract)):

    if re.match(r'^[0-9]+$', re.sub(r'^\[([0-9]*)\](.*)$', r'\g<1>', book_extract[i])):

        book_index = int(re.sub(r'^\[([0-9]*)\](.*)$', r'\g<1>', book_extract[i]))
        book_name = re.sub(r'^\[([0-9]*)\](.*)$', r'\g<2>', book_extract[i])
        new_entry = [book_index, book_name]

        revised_list.append(new_entry)

    else:
        pass

revised_list = sorted(revised_list, key=lambda x: x[0])

print("Books Identified!")

print("Creating connections to sqllite...")

# Creates a valid connection and creates 
# a relevant table to the database if it
# does not exist.
conn = sql.connect(db_path)
cursor = conn.cursor()
cursor.execute(book_define_sql)

for i in range(len(revised_list)):

    # Inserts and commits each row of the
    # book to the appropriate dimbook
    cursor.execute(book_insert_sql, revised_list[i])
    conn.commit()

cursor.close()
print("Books added to dimbook!")