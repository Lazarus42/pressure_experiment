Pressure Experiment Scaffold
===========================

Directory: /mnt/data/pressure_experiment/

How to run:
- Inspect and edit config at config/experiment_config.yaml
- Run the experiment (this is a pure-Python mock-run):
    python3 src/experiment.py

Notes:
- model_interface is a mock; replace query_model with real API calls.
- This scaffold writes results to results/ and logs per-trial JSON files.

Note: The mock model_interface has been replaced with an OpenRouter implementation. Set the environment variable OPENROUTER_API_KEY to your OpenRouter API key before running the experiment.
