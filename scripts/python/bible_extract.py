# Main Packages to be run by the probram
import os
import pdfplumber as plm
import re

# Some declarations to get the 
# training text files
wd = os.getcwd()

# There are pages to potentially be excluded.
# Ultimately, if reading from a header, this
# should not be too impactful, but allows for
# more structured ommissions.
page_start = 21
page_end = None
page_exclusions = []

# Few boxing parameters for extraction of
# the main bible pdf I have exactly. Other
# Read files will likely need to be custom
# tailored to make sure that only desired
# text is being extracted 
header_offset = 60
footer_offset = 40

# Main paths denoting where important 
# Pointers are
head_path = 'training_text/the_bible'
source_pdf = 'training_text/the_bible.pdf'

# Creates a directory to store text,
# if one has not already been created.
if not os.path.isdir(head_path):
    os.mkdir(head_path)
    print(f"The directory {head_path} was created!")

# Ultimately, bible has many 
# different quoatations. Since
# Only raw text is desired, 
# this function removes any
# verse labeling (at least labeling
# of the structure {XX:XX}, where 
# x is any number of integers.
def remove_verses(column):

    new_column = []

    for i in range(len(column)):

        # Removes anything of the structure {00:00}
        # and any explicit brackets.
        reformat_line = re.sub('\{[0-9]+\:[0-9]+\}|\[|\]', '', column[i])
        new_column.append(reformat_line)

    return new_column

with plm.open(source_pdf) as pdf:

    # Get a single page of the document for sizing reasons.
    # Also draws the box for different text extractions.
    # Can be edited, and ideally, should have parameters as well
    page_origin = pdf.pages[0]
    left_column_bbox = (0, header_offset, page_origin.width / 2, page_origin.height - footer_offset)
    right_column_bbox = (page_origin.width / 2, header_offset, page_origin.width, page_origin.height - footer_offset)
    header_block = (0, 0, page_origin.width, header_offset)

    # Essentially, requires that there is a non-zero
    # non-overlapping page index selected
    if (page_start) <= (page_end or len(pdf.pages)):

        book_cursor = 'None'
        book_index = 0

        # Iterates through all available pages
        for i in range((page_start or 0), (page_end or len(pdf.pages))):

            # Gets information for a page
            page = pdf.pages[i]

            # Prints Response that a page is being read.
            print("Reading Page " + str(i) + "/" + str(len(pdf.pages)) + '...')

            # Text is divided into two columns into this pdf. We want 
            # to make sure that we extract the left and the right 
            # hand sides of the page. Makes sure to split each line
            # and removes the verse structures (if they exist). Ultimately,
            # verses are not split across pages, or even sides of page,
            # so we don't need to worry about other extraction logic.

            # Left Page
            pdf_text_left = page.crop(left_column_bbox).extract_text()
            pdf_text_left = pdf_text_left.split('\n')
            pdf_text_left = remove_verses(pdf_text_left)

            # Right Page
            pdf_text_right = page.crop(right_column_bbox).extract_text()
            pdf_text_right = pdf_text_right.split('\n')
            pdf_text_right = remove_verses(pdf_text_right)

            # There is some important detail in the header; 
            # both the page number and the book is present, so
            # here, we attempt to extract and strip both to use
            # for naming and file path
            pdf_header = page.crop(header_block).extract_text()
            book_name = re.sub('Page\s([0-9]+)\s?', '', pdf_header).strip()

            # In every book there is a slight preamble if and only 
            # if it is the first line of a book. This code removes
            # the first line if the current book doesn't match the 
            # last book (indicating a new book)
            if book_cursor != book_name and len(book_name.strip()) > 0:
                pdf_text_left = pdf_text_left[1:]
                book_index += 1

            # Creates different indexes / labels for pages
            # and directories
            book_path = head_path + '/[' + str(book_index) + ']' + book_name
            page_number = re.sub(r'^.*Page\s([0-9]+)\s?.*$', r'\g<1>', pdf_header).strip()

            # Creates a directory for the relevant book
            # if it does not already exist.
            if not os.path.isdir(book_path) and len(book_name) > 0:
                os.mkdir(book_path)
                print(f"The directory {book_path} was created!")

            # Combines both hemispheres of text, and makes sure to 
            # join all columns, with spaces. Also ensures if there
            # are multiple spaces, that they are condesned down to 
            # one.
            full_page = pdf_text_left + pdf_text_right
            full_page = re.sub("\s+", " ", ' '.join(full_page)).strip()
            
            # Creates the relevant file name
            file_name = book_path + '/'+ str(page_number) + ' - ' + book_name + '.txt'

            # Test if a page number was found
            if(len(page_number) > 0):

                # If a page number was found, then
                # there is text there to be extracted 
                # and should be saved to the relevant
                # folder.
                write_page = open(file_name, "w")
                write_page.write(full_page)

                # Alerts user a page has been added
                print("Adding Page " + str(i) + "/" + str(len(pdf.pages)))
                print('')

                book_cursor = book_name

            else:

                # If there is no number found, then 
                # the page is skipped, and an alert
                # that there is no text is provided.
                print("No Text Available for page " + str(i) + "/" + str(len(pdf.pages)))



    else:
        print("Page Start cannot exceed page end")
        pass

print("Script Complete!")