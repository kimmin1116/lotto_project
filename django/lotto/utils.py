import random


def generate_numbers():
    """1~45에서 7개 추출, 앞 6개=당첨번호, 마지막=보너스"""
    nums = random.sample(range(1, 46), 7)
    return sorted(nums[:6]), nums[6]


def calc_rank(line_set, win_set, bonus):
    matched = len(line_set & win_set)
    has_bonus = bonus in line_set
    if matched == 6:
        return 1
    if matched == 5 and has_bonus:
        return 2
    if matched == 5:
        return 3
    if matched == 4:
        return 4
    if matched == 3:
        return 5
    return 0
