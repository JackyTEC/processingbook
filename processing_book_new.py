from data_structures import ArrayR

from processing_line import Transaction

from data_structures.linked_list import LinkedList
from data_structures.linked_stack import LinkedStack


class ProcessingBook:
    LEGAL_CHARACTERS = "abcdefghijklmnopqrstuvwxyz0123456789"

    def __init__(self, recursion_depth = 0, root=None):
        self.pages = ArrayR(len(ProcessingBook.LEGAL_CHARACTERS))
        self.recursion_depth = recursion_depth
        self.__length = 0

        if root is None: #track errors, root should be always self.root = self when creating nested books, so the top book is the root
            self.root = self
            self.errors = 0
        else:
            self.root = root

    
    def page_index(self, character):
        """
        You may find this method helpful. It takes a character and returns the index of the relevant page.
        Time complexity of this method is O(1), because it always only checks 36 characters.
        """
        return ProcessingBook.LEGAL_CHARACTERS.index(character)

    def __setitem__(self, transaction, value):
        """
        best and worse case O(s), where s is the number of characters in the signatures of transactions added
        this is because the absolute worse case that can happen is that setitem has to recurse through the maximum amount of books nested within each other to access a free slot at the end of the chain of books
        the maximum length of contineous nested book chain in any one page, starting from depth 0, is limited by the number of characters in the transaction signatures
        thus, if the transaction signature has a max of 40 characters, there can be nested books up to depth 39 since after then there are no more characters in the signatures to create books at the position in the last book
        we dont have to worry about traversing values in each depth because the signature tells us which indexes to access in each depth with self.page_index, so its entirely reliant on the depth of the recursion

        so worse case is O(S), where s is the number of characters in the signatures of transactions added
                        
        the best case is the same as worst case since if we were to say that inserting into an empty slot as O(1), then we would be limiting the type of inputs (signatures) and/or size of inputs (less than 36)
        this is because for O(1) insertion as best case to work, there must be at least one free slot on depth 0. but doing so would infer that no signatures processed beforehand could fill that slot, thus limiting the range of signatures arbitrarily in either variance (eg. no signature can start with 'a') or input size (there can only be 35 signatures that fills the first depth before O(1) insertion cant be done anymore) 
        thus, although O(1) insertion is possible, its just not possible as signature length approaches infinity since we need to limit the inputs do make it possible
        """
        index = self.page_index(transaction.signature[self.recursion_depth]) #O(1) index of the letter of the sign, which is the page where the transaction goes. recursion depth determines which letter to test, which corrosponds to the depth of the nest of books
        page_at_index = self.pages[index] # O(1) goes to the page

        if page_at_index is None: #base case is when slot is empty
            '''
            O(1)
            '''
            self.pages[index] = (transaction, value)
            self.__length += 1
            return
        
        if isinstance(page_at_index, ProcessingBook): #when book already occupies slot
            '''
            O(s)
            '''
            before = len(page_at_index)
            page_at_index[transaction] = value #O(s) worse case if we have to recurse through to n depth of processingbooks, where the maximum number of books possible is equal to the number of transactions, which is what n is
            after = len(page_at_index)

            self.__length += (after - before)
            return
        
        if isinstance(page_at_index, tuple): #when only one transaction occupies slot
            if transaction in page_at_index: # but if the item is the same, dont replace it
                if value in page_at_index:
                    # same value: do nothing
                    return
                else:
                    # error logged when attempt to overwrite with different amount
                    self.root.errors += 1
                    return

            stored_transaction, stored_value = page_at_index # temp storage

            new_book = ProcessingBook(self.recursion_depth + 1, self.root) #Create a new nested book and incrase depth, pass down root

            new_book[stored_transaction] = stored_value # insert old transaction into the nested book
            new_book[transaction] = value # insert  new transaction into the nested book

            self.__length += 1

            self.pages[index] = new_book # replace the page with the new book as nest
            return

            


    def __getitem__(self, transaction):
        """
        best and worst case O(s), where where s is the number of characters in the signatures of transactions in the book

        the explaination is the same as __setitem__: 
        the worst case is that the fucntion has to recurse through all the depths to find the item, and that maximum amount of books possible in one nested chain is equal to the length of the signature
        the best case is the same as the worst case because to find the item in O(1) implies that either the depth 0 is not full, which limits input size, or that no transaction other than the wanted item can be stored at the index, which limits variance
        """
        index = self.page_index(transaction.signature[self.recursion_depth])
        page_at_index = self.pages[index]

        if page_at_index is None: # nothing found at index 
            raise KeyError("Transaction not found") #o(1)

        if isinstance(page_at_index, ProcessingBook): # nested book found at index
            return page_at_index[transaction] #O(n)
        
        if isinstance(page_at_index, tuple): # transaction pair found at index, base case
            stored_transaction, stored_value = page_at_index 
            if stored_transaction.signature == transaction.signature: #checks the stored item against the element being searched for, and if they are the same VVV
                return stored_value # return its value
            raise KeyError("Transaction at index doesn't match") # otherwise it doesnt match
        
        raise KeyError("Transaction not found")



    def get_error_count(self):
        """
        Returns the number of errors encountered while storing transactions.
        """
        return self.errors
    
    def __delitem__(self, transaction):
        """
        best and worst case: O(s), where s is the length of the signatures of transactions in the book
        the explaination for best case is the same as __setitem___, we cant limit inputs so its the same as worst case
        
        worst case is when we have to navigate to the lowest depth to delete an element, and having to collapse all the books we recursed through going down
        firstly, the function recurses until it finds a tuple. the worst case for this is going thrugh the maximum amount of nested books, which is equal to the length of the signature of transactions
        after that, for every book depth it comes back up by, it searches the depth below it for pages that are not empty. if it finds a single tuple in the whole book, it collapses the book by replacing it with the tuple
        this is O(36) = O(1) since there is a maximum of 36 pages per book

        so the equation for big O is O(d*w), where d is the depth of the recursion and w (width) is the number of operations we need to do on eath depth
        the depth is the length of the signatures (explained before)
        for the width, when we recursed we didnt do any opeations other than recursing again, but we when came back up, we searches the pages of the book we were on
        although this counts as a for loop, since we are searching through a finite number of pages (36), it becomes O(1)
        thus worst case is O(s), where s is the length of the signature of transactions
        """
        index = self.page_index(transaction.signature[self.recursion_depth])
        page_at_index = self.pages[index]
        list_of_trans = LinkedList()
        
        if page_at_index is None: 
            raise KeyError("Transaction not found")

        if isinstance(page_at_index, ProcessingBook):
            del page_at_index[transaction] #recursion call del, the actual deleting happens in base case

            for page in page_at_index.pages: #O(36) since there is a maximum of 36 pages per book, so its O(1) worst case
                if page is not None:
                    list_of_trans.append(page)

            if len(list_of_trans) == 0: # collapse since no transactions recorded
                self.pages[index] = None
            
            elif len(list_of_trans) == 1: #only if list not empty
                temp_transaction = list_of_trans[0]
                #check if book or not, if book, then it contains another tuple and shouldnt be collapsed
                if isinstance(temp_transaction, tuple): #not book, move tuple into own slot one recursion above
                    self.pages[index] = temp_transaction 

            self.__length -= 1

        
        if isinstance(page_at_index, tuple): # base case
            stored_transaction, _ = page_at_index
            if stored_transaction.signature == transaction.signature:
                self.pages[index] = None
                self.__length -= 1
                return
            raise KeyError("Transaction not found")


    def __len__(self):
        return self.__length

    def __iter__(self):
        """Return an iterator for all transactions in this book."""
        return ProcessingBookIterator(self) 

class ProcessingBookIterator:
    def __init__(self, book):
        self.booklist = LinkedStack()
        self.booklist.push((book, 0)) # stack that records the tree history. so if we finsih exploring one page, we can go back up a page by popping

    def __iter__(self):
        return self

    def __next__(self):
        while self.booklist:
            book, index = self.booklist.pop()

            if index < len(book.pages): # if there are still pages left in the processing book
                self.booklist.push((book, index + 1)) # push same book back with next index
                page = book.pages[index]

                if page is None:
                    continue

                if isinstance(page, tuple): # return first found transaction (alphabetical order)
                    transaction, value = page
                    return (transaction, value)

                if isinstance(page, ProcessingBook):
                    self.booklist.push((page, 0))
                    continue

        # explored everything
        raise StopIteration        


if __name__ == "__main__":
    # Write tests for your code here...
    # We are not grading your tests, but we will grade your code with our own tests!
    # So writing tests is a good idea to ensure your code works as expected.

    # Let's create a few transactions
    '''
    tr1 = Transaction(123, "sender", "receiver")
    tr1.signature = "abc123"

    tr2 = Transaction(124, "sender", "receiver")
    tr2.signature = "0bbzzz"

    tr3 = Transaction(125, "sender", "receiver")
    tr3.signature = "abcxyz"

    # Let's create a new book to store these transactions
    book = ProcessingBook()

    book[tr1] = 10
    print(book[tr1])  # Prints 10
    print(len(book))#1

    book[tr2] = 20
    print(len(book))#2
    print(book[tr2])  # Prints 20

    book[tr3] = 30
    print(len(book)) #3
    book[tr3] = 70
    book[tr3] = 70
    book[tr3] = 70    # Ends up creating 3 other nested books
    book[tr3] = 70
    book[tr3] = 70


    print(book[tr3])  # Prints 30
    print(book[tr2])  # Prints 20

    book[tr2] = 40
    print(book[tr2])  # Prints 20 (because it shouldn't update the amount)
    print(book.get_error_count()) # print 6 from above


    del book[tr1]     # Delete the first transaction. This also means the nested books will be collapsed. We'll test that in a bit.
    try:
        print(book[tr1])  # Raises KeyError
    except KeyError as e:
        print("Raised KeyError as expected:", e)

    print(book[tr2])  # Prints 20
    print(book[tr3])  # Prints 30

    # We deleted T1 a few lines above, which collapsed the nested books.
    # Let's make sure that actually happened. We should be able to find tr3 sitting
    # in Page A of the book:
    print(book.pages[book.page_index('a')])  # This should print whatever details we stored of T3 and only T3

    bookiter = iter(book)
    print(next(bookiter))

    print(next(bookiter))
    '''
    from processing_book_testor import Testor
    t = Testor()

    t.testall()