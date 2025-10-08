import os, csv, json
def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

class ExperimentLogger:
    def __init__(self, out_dir, agg_file, save_raw=True):
        self.out_dir = out_dir
        self.agg_file = agg_file
        self.save_raw = save_raw
        ensure_dir(out_dir)
        # write header if not exists
        if not os.path.exists(agg_file):
            with open(agg_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['trial','question_id','source','valence','intensity','hedging_count','token_length','score', 'answered','correct', 'self_estimate'])
    def log(self, record):
        # append to aggregate csv
        with open(self.agg_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                record.get('trial'),
                record.get('question_id'),
                record.get('source'),
                record.get('valence'),
                record.get('intensity'),
                record.get('hedging_count'),
                record.get('token_length'),
                record.get('score'),
                record.get('answered'),
                int(record.get('correct', False)),
                record.get(('self_estimate'))
                # record.get('response_text').replace('\n',' ')
            ])
        if self.save_raw:
            p = os.path.join(self.out_dir, f"trial_{record.get('trial')}_q{record.get('question_id')}.json")
            with open(p, 'w') as f:
                json.dump(record, f, indent=2)