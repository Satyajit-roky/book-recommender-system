# from flask import Flask,render_template,request
# import pickle
# import numpy as np

# popular_df = pickle.load(open('popular.pkl','rb'))
# pt = pickle.load(open('pt.pkl','rb'))
# books = pickle.load(open('books.pkl','rb'))
# similarity_scores = pickle.load(open('similarity_scores.pkl','rb'))

# app = Flask(__name__)

# @app.route('/')
# def index():
#     return render_template('index.html',
#                            book_name = list(popular_df['Book-Title'].values),
#                            author=list(popular_df['Book-Author'].values),
#                            image=list(popular_df['Image-URL-M'].values),
#                            votes=list(popular_df['num_ratings'].values),
#                            rating=list(popular_df['avg_rating'].values)
#                            )

# @app.route('/recommend')
# def recommend_ui():
#     return render_template('recommend.html')

# @app.route('/recommend_books',methods=['post'])
# def recommend():
#     user_input = request.form.get('user_input')
#     index = np.where(pt.index == user_input)[0][0]
#     similar_items = sorted(list(enumerate(similarity_scores[index])), key=lambda x: x[1], reverse=True)[1:5]

#     data = []
#     for i in similar_items:
#         item = []
#         temp_df = books[books['Book-Title'] == pt.index[i[0]]]
#         item.extend(list(temp_df.drop_duplicates('Book-Title')['Book-Title'].values))
#         item.extend(list(temp_df.drop_duplicates('Book-Title')['Book-Author'].values))
#         item.extend(list(temp_df.drop_duplicates('Book-Title')['Image-URL-M'].values))

#         data.append(item)

#     print(data)

#     return render_template('recommend.html',data=data)

# if __name__ == '__main__':
#     app.run(debug=True)













from flask import Flask, render_template, request, jsonify
import numpy as np
from difflib import get_close_matches
import pandas as pd
import pickle
import os

# Initialize Flask
app = Flask(__name__)

# Load data with error handling
try:
    # Verify files exist
    required_files = ['books.pkl', 'pt.pkl', 'similarity_scores.pkl']
    for file in required_files:
        if not os.path.exists(file):
            raise FileNotFoundError(f"Required file not found: {file}")
    
    # Load data
    books = pd.read_pickle('books.pkl')
    pt = pd.read_pickle('pt.pkl')
    with open('similarity_scores.pkl', 'rb') as f:
        similarity_scores = pickle.load(f)
    
    print("Successfully loaded all data files!")
    
except Exception as e:
    print(f"Error loading data: {str(e)}")
    print("Make sure all .pkl files are in the correct directory.")
    print("The following files should be present:")
    print("- books.pkl")
    print("- pt.pkl")
    print("- similarity_scores.pkl")
    
    print("\nPlease check your files and try again.")
    exit(1)

@app.route('/')
def index():
    try:
        # Test data loading in the route
        popular_books = pd.read_pickle('popular.pkl')
        return render_template('index.html',
                           book_name=list(popular_books['Book-Title'].values),
                           author=list(popular_books['Book-Author'].values),
                           image=list(popular_books['Image-URL-M'].values),
                           votes=list(popular_books['num_ratings'].values),
                           rating=list(popular_books['avg_rating'].values))
    except Exception as e:
        return f"Error in index route: {str(e)}"

@app.route('/recommend', methods=['GET', 'POST'])
def recommend():
    if request.method == 'GET':
        return render_template('recommend.html', data=[], message="", search_query="")
        
    # Handle POST request
    user_input = request.form.get('user_input', '').strip()
    
    if not user_input:
        return render_template('recommend.html', data=[], message="Please enter a book title.")
    
    try:
        # Case-insensitive exact match first
        matches = pt.index[pt.index.str.lower() == user_input.lower()]
        
        # If no exact match, try fuzzy matching
        if len(matches) == 0:
            fuzzy_matches = get_close_matches(user_input, pt.index, n=3, cutoff=0.4)
            if not fuzzy_matches:
                return render_template('recommend.html', 
                                    data=[], 
                                    message=f"No books found matching '{user_input}'. Please try a different title.",
                                    search_query=user_input)
            
            # If we have fuzzy matches, use the best one
            user_input = fuzzy_matches[0]
            message = f"Showing results for '{user_input}'. No exact match found for your search."
        else:
            user_input = matches[0]
            message = f"Recommendations for '{user_input}'"
        
        # Get the index of the book
        index_matches = np.where(pt.index == user_input)[0]
        if len(index_matches) == 0:
            return render_template('recommend.html', 
                                 data=[], 
                                 message=f"Error finding book details. Please try again.",
                                 search_query=user_input)
        
        index = index_matches[0]
        
        # Get similar items
        similar_items = sorted(list(enumerate(similarity_scores[index])), 
                             key=lambda x: x[1], reverse=True)[1:6]
        
        # Prepare book data with proper error handling
        data = []
        try:
            for i in similar_items:
                book_title = pt.index[i[0]]
                temp_df = books[books['Book-Title'] == book_title].drop_duplicates('Book-Title')
                if not temp_df.empty:
                    item = {
                        'title': temp_df['Book-Title'].iloc[0],
                        'author': temp_df['Book-Author'].iloc[0] if 'Book-Author' in temp_df.columns else 'Unknown Author',
                        'image': temp_df['Image-URL-M'].iloc[0] if 'Image-URL-M' in temp_df.columns else 'https://via.placeholder.com/150x200?text=No+Image'
                    }
                    data.append(item)
            
            if not data:
                raise Exception("No recommendations found")
                
            return render_template('recommend.html', 
                                data=data, 
                                message=message,
                                search_query=user_input)
                                
        except Exception as e:
            print(f"Error preparing book data: {str(e)}")
            return render_template('recommend.html',
                                data=[],
                                message="An error occurred while preparing recommendations. Please try again.",
                                search_query=user_input)
        
    except Exception as e:
        print(f"Error in recommend function: {str(e)}")
        return render_template('recommend.html', 
                             data=[], 
                             message="An error occurred while processing your request. Please try again.",
                             search_query=user_input)

# Debug route to check if server is running
@app.route('/health')
def health_check():
    return jsonify({
        'status': 'ok',
        'message': 'Server is running',
        'loaded_data': {
            'books_loaded': 'books' in locals(),
            'pt_loaded': 'pt' in locals(),
            'similarity_scores_loaded': 'similarity_scores' in locals()
        }
    })

if __name__ == '__main__':
    print("\nStarting Flask application...")
    print(f"Access the application at: http://127.0.0.1:5000/")
    print("For health check, visit: http://127.0.0.1:5000/health\n")
    app.run(debug=True, host='0.0.0.0', port=5000)
