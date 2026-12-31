"""Run the exported trained random forest using Python's standard library."""
import gzip
import json
import math
import struct
from pathlib import Path


class Forest:
    def __init__(self, path):
        with gzip.open(Path(path), 'rt', encoding='utf-8') as stream:
            self.model = json.load(stream)
        self.classes_ = self.model['classes']

    def predict_proba(self, row):
        numeric = ['quantity_value', 'category_count', 'label_count', 'country_count', 'brand_count', 'name_length']
        categorical = ['category', 'brand', 'packaging', 'quantity_unit']
        m = self.model
        values = []
        for i, key in enumerate(numeric):
            value = row[key]
            if value is None or not math.isfinite(value):
                value = m['median'][i]
            values.append((value - m['mean'][i]) / m['scale'][i])
        for key, categories in zip(categorical, m['categories']):
            values.extend(float(row[key] == category) for category in categories)
        # scikit-learn trees evaluate inputs as float32.
        values = [struct.unpack('f', struct.pack('f', value))[0] for value in values]
        scores = [0.0] * len(self.classes_)
        for tree in m['trees']:
            node = tree[0]
            while len(node) == 4:
                left, right, feature, threshold = node
                node = tree[left if values[feature] <= threshold else right]
            for i, probability in enumerate(node):
                scores[i] += probability
        return [score / len(m['trees']) for score in scores]
