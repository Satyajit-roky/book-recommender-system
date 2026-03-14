import os
import pickle
import traceback
BASE_DIR = r"c:\Users\satya\Downloads\book-recommender-system-master\book-recommender-system-master"
files = ['popular.pkl','pt.pkl','books.pkl','similarity_scores.pkl']
for name in files:
    path = os.path.join(BASE_DIR, name)
    print('\n---', name, '---')
    print('exists:', os.path.exists(path))
    if not os.path.exists(path):
        continue
    try:
        obj = pickle.load(open(path, 'rb'))
        print('type:', type(obj))
        # If it's a pandas DataFrame-like, try to import pandas and show head
        try:
            import pandas as pd
            if isinstance(obj, pd.DataFrame):
                print('pandas DataFrame with shape:', obj.shape)
                print(obj.head(2).to_string())
        except Exception as e:
            print('pandas preview failed:', e)
    except Exception:
        traceback.print_exc()
print('\nDone')
