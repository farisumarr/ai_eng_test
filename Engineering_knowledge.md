# Engineering Knowledge AI Agent Test
1. Describe differences between REST API, MCP in the context of AI.
- Rest API is for communicating data between user and server, with rigid requirements. Developers have written what's the input and what's the output in JSON. While MCP is a protocol for all the AI Agent so AI can discover and use tools from the Application Side with the right context.

2. How REST API, MCP, can improve the AI use case.
- The system that is already built by Rest API is only providing the communication between User, Server, DB. Well, when a new subject appears, the AI Agent, the AI Agent needs to be involved in that flow, so User -> AI Agent -> Server -> DB. MCP can be built on top of the Rest API to communicate the API list and capabilities to the AI Agent. So when the API is updated, the AI Agent will also have the information because of the MCP.

3. How do you ensure that your AI agent answers correctly?
- We need to give our AI Agent a clear set of tools (not overlapping and not biased in meaning). And also we need to test it and try it for the cases that may occur. We can track what tools it called, check if the reasoning is valid, check if the object taken from the tools is correct. Test it by tracing what the AI Agent does.

4. Describe what can you do with Docker / Containerize environment in the context of AI
- We can deploy our AI App dependencies in one container so the app can perform the same, both in our local and when deployed. The dependencies are such as: Vector DB, LLM, AI App, etc.

5. How do you finetune the LLM model from raw ?
- To finetune the LLM model, we start from pre-trained model and continue training it by adjusting the weights of neuron connections (edge). Basically, we evaluate the model's prediction, and we calculate the loss. We do the 'Backpropagation' process to calculate the gradient, then gradient descent uses it to calculate the new weights that minimizes the loss. There is also a learning rate to adjust the scale of the weight changes.