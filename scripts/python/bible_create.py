# Required modules
import os
import pandas as pd
import re
import sqlite3 as sql
import random as rnd

# Default options to create text
word_advance = 3  # Options: 0, 1, 2, 3, 4
word_advance_options = ['one', 'two', 'three', 'four']
word_advance_path = 'scripts/sql/word_advance/' + word_advance_options[word_advance] + '_word_advance.sql'
db_path = 'sqlite/the_bible.db'
start_word = ''
book_exclusions = []

paragraph_length = 100

if len(book_exclusions) > 0:
        book_exclusions = "('" + "', '".join([str(x) for x in book_exclusions]) + "')"
else:
    book_exclusions = "('')"

# Script to read main table to the
# sqlite data base
with open(word_advance_path) as sql_txt:
    word_advance_sql = sql_txt.read()

print("Creating connections to sqllite...")

# Creates a valid connection and creates 
# a relevant table to the database if it
# does not exist.
conn = sql.connect(db_path)
cursor = conn.cursor()

def get_next_words(word):

    counter = 0
    word_base = []

    # Increments value
    counter += 1
        
    word_advance = word_advance_sql

    word_advance = re.sub(r'\@wordvalue', "'" + word + "'", word_advance)
    word_advance = re.sub(r'\@booklist', book_exclusions, word_advance)

    df = pd.read_sql_query(word_advance, conn)


    # Essentially, handles if there is no
    # text to be found in the initial query
    if len(df) == 0:
                
        # Effectively, comments out filters
        # So a different 
        word_advance_sec = word_advance_sql
        word_advance_sec = re.sub(r'\n(.*\@wordvalue)', '\n\tand upper(substr(x.firstword, 1, 1)) = substr(x.firstword, 1, 1)\n-- '+ r'\g<1>', word_advance_sec)
        word_advance_sec = re.sub(r'\n(.*\@booklist)', '\n-- '+ r'\g<1>', word_advance_sec)

        # print(word_advance_sec)

        # Effectively reads the whole query regardless
        # of word exclusions (so program advances)
        df = pd.read_sql_query(word_advance_sec, conn)

    instance_count = df['total'].unique()[0]
    choice_number = rnd.randint(1, instance_count)

    df = df[(df['cumulativecountstart'] <= choice_number) & (df['cumulativecountend'] >= choice_number)]

    return df 

paragraph_define = []
islastendsentence = False
counter = 0
while True:

    # Helpful for testing how
    # much is being aggregated.
    counter += 1
    print(counter)
     
    if len(paragraph_define) == 0:
        word_search = start_word
    else:
        word_search = paragraph_define[-1]
     
    entry_df = get_next_words(word_search)

    # islastendsentence = bool(entry_df['islastendsentence'].iloc[0])
    word_columns = [x for x in entry_df.columns.tolist() if re.match(r'.*word$', x)]
    
    new_entries = entry_df[word_columns].iloc[0].to_list()[1:]
    islastendsentence = bool(re.search(r'^.*[?.!]', new_entries[-1]))
    paragraph_define.extend(new_entries)

    if len(paragraph_define) > paragraph_length and islastendsentence:
        break
         
    # print(paragraph_define)
    # print(islastendsentence)

print('Aggregation Complete! Below is the following results:')

final_paragraph = ' '.join(paragraph_define).strip()
print(final_paragraph)

conn.close()