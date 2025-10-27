# Required modules
import os
import pandas as pd
import re
import sqlite3 as sql

# These are some default values that end up
# being used. This entire script is very
# conditional based off the text structure,
# so is also worth noting that if there is not
# the same structure to books, chapters, pages,
# the script will not fail. 5 is also used as
# the chunk_number ultimately as well, as goal
# is to test the correct degrees of freedom to
# get the best number of word chunks to predict
# language models
chunk_number = 5
db_path = 'sqlite'
bible_define_path = 'scripts/sql/factbiblequintuple.sql'
bible_insert_path = 'scripts/sql/bible_text_insert.sql'
bible_path = 'training_text/the_bible'
book_extract = [re.sub(r'^.*(\[[0-9]+\].*)$', r'\g<1>', x[0]) for x in os.walk(bible_path)]

# Script to read main table to the
# sqlite data base
with open(bible_define_path) as sql_txt:
    bible_define_sql = sql_txt.read()

with open(bible_insert_path) as sql_txt:
    bible_insert_sql = sql_txt.read()

# Script to read the insert script into
# the main sqlite table

# Book Exclusions should be the numerical index 
# for which a book should be excluded (if it is)
# For example, if Matthew should be excluded, it 
# is the 40th book, so 40 should be input. If 
# no exclusions are necesasary, leave the list
# empty.
book_exclusions = []

# Here we are attempting to create a list
# of all entries that have the form 
# "[(Book Index)]Book Name", and from there,
# create a comprehensive list of the books,
# indices, and directory names to be used
# for other extraction.
print("Determining Books to Read...")
revised_list = []

for i in range(len(book_extract)):

    if re.match(r'^[0-9]+$', re.sub(r'^\[([0-9]*)\](.*)$', r'\g<1>', book_extract[i])):

        book_index = int(re.sub(r'^\[([0-9]*)\](.*)$', r'\g<1>', book_extract[i]))
        book_name = re.sub(r'^\[([0-9]*)\](.*)$', r'\g<2>', book_extract[i])
        folder_name = book_extract[i]
        new_entry = [book_index, book_name, folder_name]

        revised_list.append(new_entry)

    else:
        pass

revised_list = sorted(revised_list, key=lambda x: x[0])

print("Books Identified!")

# Here, we begin attempting to read all files, in order.
full_import = []
print("Determining Page Order...")

for i in range(len(revised_list)):

    # These are details for book
    # associations for the folder
    # part of the loop
    book_index = revised_list[i][0]
    book_name = revised_list[i][1]
    dir_name = revised_list[i][2]
    book_dir = bible_path + "/" + revised_list[i][2]

    # We only want to handle 
    # text details that are not explicitly
    # excluded from above
    if not book_index in book_exclusions:
        
        # Reads files in respective folder,
        # but only text files so erroneous
        # files are not accidentally included
        book_files = os.listdir(book_dir)
        book_files = [i for i in book_files if re.match('^[0-9]+\s\-\s.*\.txt$', i)]

        # Iterates through each page listing
        # in the respective folder
        for j in range(len(book_files)):

            # Finds the page index, and then creates a list of 
            # page and directory information for the respective 
            # text information. Appends detail to a more comprehensive
            # list.
            page_index = int(re.sub(r'^([0-9]*)\s\-\s(.*)\.txt$', r'\g<1>', book_files[j]))
            page_detail = [page_index, book_files[j], book_index, book_name, dir_name]
            full_import.append(page_detail)

    else:
        pass

full_import = sorted(full_import, key=lambda x: (x[2], x[0]))
print("Page Order Identified!")

print("Creating connections to sqllite...")

# Creates a valid connection and creates 
# a relevant table to the database if it
# does not exist.
conn = sql.connect(db_path + '/' + 'the_bible.db')
cursor = conn.cursor()
cursor.execute(bible_define_sql)

# Begins reading all page information
# that is in our comprehensive page
# listing
print("Extracting Page Text...")

for i in range(len(full_import)):
# for i in range(1):

    print("Reading Page " + str(i + 1) + '/' + str(len(full_import)) + '...')

    # Determines the relative path
    # for text to be read
    page_rel_path = bible_path + '/' + full_import[i][4] + '/' + full_import [i][1]
    page_name = full_import[i][1]
    book_index = [full_import[i][2], None]
    book_name = full_import[i][3]

    # Opens and reads page details
    with open(page_rel_path) as p:
        page_text = p.read()
        page_text = re.sub(r'\s+', ' ', page_text)
        page_text = page_text.split(' ')

    for j in range(len(page_text)):

        # Effectively, if a chunk grouping cannot 
        # be met, we want to read from the page ahead
        if j > (len(page_text) - (chunk_number)):

            # Only attempts to read the page ahead
            # if it's still in range of the other
            # books (ie, it cannot be the last page)
            if (i + 1) < len(full_import):

                page_rel_path_next = bible_path + '/' + full_import[i + 1][4] + '/' + full_import[i + 1][1]
                book_index_add = [full_import[i + 1][2], None]

                # Effectively, if the current book
                # is not the same as the next imported
                # book read 
                if book_index != book_index_add:
                    book_index = [book_index[0], book_index_add[0]]
                else:
                    book_index = [book_index[0], None]

                # Opens and reads next page details
                with open(page_rel_path_next) as np:
                    page_text_next = np.read()
                    page_text_next = re.sub(r'\s+', ' ', page_text_next)
                    page_text_next = page_text_next.split(' ')

                # Adds additional text from proceeding
                # page text 
                page_text.extend(page_text_next)

            else: 

                # Ensures if there are no more leading values 
                # that None Values are then put in place (this 
                # is done to preserve length of the list)
                if len(page_text[j:(j + chunk_number)]) < chunk_number:

                    # Creates an empty list and repeats
                    # it as long as the chunk number 
                    # (which should always be sufficient)
                    empty_list = [None] * chunk_number
                    page_text.extend(empty_list)


                book_index = [book_index[0], None]

        else:

            pass

        chunked_text = page_text[j:(j + chunk_number)]
        chunked_text.extend(book_index)

        # Adds the list values and commits them
        cursor.execute(bible_insert_sql, chunked_text)
        conn.commit()

        # This is just a lot. Was inserted because
        # it was taking a while, but that's just 
        # because there's 700K word groupings being
        # inserted.
        # print('Inserting phrase ' + str(j + 1) + '/' + str(len(page_text)) + ' to database...')

# Closes the SQL Connection
conn.close()

print('All Page Details Read and Written!')