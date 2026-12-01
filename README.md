First, install all dependencies from the 4 requirement files found in the Chatbot folder using the *pip install -r "requirements_[name].txt"* command.

The project is divided in 2 modules, the chunking module and the API module.

Chunking:
* Place the source file in the Source folder. This is the input context for the Agent. You can see some examples in the Examples folder.
* In the chunking.py file, change the path to your file. The preprocessing function can also be called from main.py
* In the Source folder, a json file will be generated. Make sure the relevant information blocks are tagged as "NarrativeText".
* Make sure to set up a MongoDB API Key and database on the config file so the chunks can be uploaded.
* Place the config file in your etc/config system folder and make sure the path is correct in the get_config_json function in chatbot/common/utils/common_funtions.py

API setup:
* Modify the config file to set up the variables for your system, including LLM model API key (gpt-4o was used for testing). Feel free to adapt the code to other models.
* Include a context/purpose and instructions for the agent in the config file on the specified field, or use the example one.
* Save the file in the etc/config folder on your system, making sure the path is correct in the get_config_json function mentioned earlier.
* Execute chatbot/api/main.py
* Open browser and type 0.0.0.0 in the url bar to test the API.
