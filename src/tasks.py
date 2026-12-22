from pyspark import SparkContext, RDD
from typing import Literal


def load_dataset(sc: SparkContext, file_path: str, wine_type: str) -> RDD:
    lines = sc.textFile(file_path)
    header = lines.first()
    rows = lines.filter(lambda line: line != header)
    return rows.map(lambda line: line.split(";") + [wine_type])


def filter_wines_by_quality(data_rdd: RDD, quality_threshold: int,
                            comparator: Literal["gte", "lte"]) -> RDD:
    if comparator == "gte":
        return data_rdd.filter(lambda row: int(row[11]) >= quality_threshold)

    if comparator == "lte":
        return data_rdd.filter(lambda row: int(row[11]) <= quality_threshold)

    raise ValueError("Invalid comparator. Use 'gte' or 'lte'.")


def compute_average_feature(data_rdd: RDD, feature_index: int) -> float:
    def partOp(acc: tuple[int, float], x: int | float):
        return (acc[0] + 1, acc[1] + x)
    
    def totalOp(acc1: tuple[int, float], acc2: tuple[int, float]):
        return (acc1[0] + acc2[0], acc1[1] + acc2[1])
        
    values = data_rdd.map(lambda row: float(row[feature_index]))
    count, total = values.aggregate((0, 0.0), partOp, totalOp)
    if count == 0:
        return 0.0
    return total / count

    


def quality_distribution(data_rdd: RDD) -> RDD:
    pairs = data_rdd.map(lambda row: (int(row[11]), 1))
    return pairs.reduceByKey(lambda a, b: a + b)


def compute_analysis_by_type(data_rdd: RDD) -> RDD:
    pairs = data_rdd.map(lambda row: (row[12], (1, float(row[10]))))
    totals = pairs.reduceByKey(lambda a, b: (a[0] + b[0], a[1] + b[1]))
    return totals.mapValues(lambda v: v[1] / v[0])


def save_rdd_to_file(rdd: RDD, output_path: str) -> None:
    lines = rdd.map(lambda pair: f"{pair[0]}: {pair[1]}")
    lines.saveAsTextFile(output_path)