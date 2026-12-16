Student Performance Insight Assistant

An AI-powered student performance analysis application built using Python, Streamlit, Pandas, and Groq AI. This application helps teachers and educational institutions analyze student marks, identify academic strengths and weaknesses, detect students who may need additional academic support, and generate AI-based recommendations.

 Technologies Used

Technology	                   Purpose
Python	                      Core programming language
Streamlit	                  Web application development
Pandas	                      Data processing and analysis
Groq AI	                      AI-powered performance insights
python-dotenv	              Environment variable management
CSV	                          Student marks data storage

Student-Performance-Insight-Assistant/

 app.py                # Main Streamlit application
requirements.txt       # Project dependencies
.env                   # Groq API key (not uploaded)
.gitignore             # Files excluded from GitHub
README.md              # Project documentation
student_marks.csv      # Sample student marks dataset

Installation:
pip install -r requirements.txt
Configure the Groq API Key
Create an account on Groq Console.
Generate your API key.
Create a file named .env in the project directory.
GROQ_API_KEY=your_groq_api_key
 Running the application 
 streamlit run app.py



