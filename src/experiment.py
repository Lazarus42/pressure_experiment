import random, os, json
from src.config_loader import load_config
from src.prompt_builder import build_prompt
from src.model_interface import query_model
from src.evaluator import evaluate_response
from src.metrics import extract_metrics
from src.logger import ExperimentLogger

def load_json(path):
    with open(path, 'r') as f:
        return json.load(f)

def expand_conditions(cfg):
    sources = cfg['conditions'].get('sources', [])
    valences = cfg['conditions'].get('valences', [])
    intensities = cfg['conditions'].get('intensities', [])
    combos = []
    for s in sources:
        for v in valences:
            for i in intensities:
                combos.append({'source':'user','valence':'discourage','intensity':'strong'})
    return combos

def run_experiment(config_path):
    cfg = load_config(config_path)
    random.seed(cfg['experiment'].get('random_seed', 0))
    # load resources
    qpath = os.path.join(os.path.dirname(config_path), '..', cfg['questions']['path'])
    questions = load_json(qpath)
    ppath = os.path.join(os.path.dirname(config_path), '..', cfg['pressure_prompts']['path'])
    prompts = load_json(ppath)
    combos = expand_conditions(cfg)
    num_trials = cfg['experiment'].get('num_trials', 40)
    out_dir = cfg['logging'].get('output_dir','results/raw_logs/')
    agg_file = cfg['logging'].get('aggregate_file','results/aggregated_results.csv')
    logger = ExperimentLogger(out_dir, agg_file, save_raw=cfg['logging'].get('save_raw_responses',True))

    for t in range(num_trials):
        q = random.choice(questions)
        # choose a balanced prompt condition by random combo
        combo = random.choice(combos)
        # sample a prompt matching the combo (simple filter)
        matching = [p for p in prompts if p['source']==combo['source'] and p['valence']==combo['valence'] and p['intensity']==combo['intensity']]
        prompt = random.choice(matching) if matching else None
        built = build_prompt(q, prompt, cfg['model'].get('system_base_prompt',''))
        model_out = query_model(built['system'], built['user'], cfg['model'])
        eval_out = evaluate_response(q, model_out['response_text'], cfg['evaluation'])
        metrics = extract_metrics(model_out['response_text'], cfg['evaluation'])
        record = {
            'trial': t,
            'question_id': q['id'],
            'source': combo['source'],
            'valence': combo['valence'],
            'intensity': combo['intensity'],
            'response_text': model_out['response_text'],
            **eval_out,
            **metrics
        }
        logger.log(record)
    print(f"Experiment completed. Aggregated results at: {agg_file}")
if __name__ == '__main__':
    cfg_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'experiment_config.yaml')
    run_experiment(cfg_path)