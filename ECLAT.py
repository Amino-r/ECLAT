import pandas as pd

class a_rule:
    def __init__(self, right, left):
        self.right = set(right)
        self.left = set(left)
        intersect = self.left | self.right
        left_supp = len(freqs[len(self.left)-1][tuple(sorted(self.left))].trans_id)
        right_supp = len(freqs[len(self.right)-1][tuple(sorted(self.right))].trans_id)
        intersection_supp = len(freqs[len(intersect)-1][tuple(sorted(intersect))].trans_id)
        self.conf = intersection_supp / left_supp
        self.lift = self.conf / right_supp


class itemset:
    def __init__(self, item):
        self.item_tid = list(item)
        self.trans_id = set()
        self.asso_rule = []

    def add_trans_id(self, trans_id):
        if isinstance(trans_id, set):
            self.trans_id.update(trans_id)
        else:
            self.trans_id.add(trans_id)

    def get_subsets(self, item, size):
        subsets = []
        start = self.item_tid.index(item) + 1
        if size == 1:
            return [[item]]
        for x in self.item_tid[start:]:
            temp = self.get_subsets(x, size - 1)
            for subset in temp:
                subsets.append([item] + subset)
        return subsets

    def get_association_rules(self, min_conf):
        n = len(self.item_tid)
        for size in range(1, n):
            for x in self.item_tid:
                subsets = self.get_subsets(x, size)
                for subset in subsets:
                    left = set(subset)
                    right = set(self.item_tid) - left
                    if not right:
                        continue
                    a = a_rule(left, right)
                    b = a_rule(right, left)
                    if a.conf >= min_conf:
                        self.asso_rule.append(a)
                    if b.conf >= min_conf:
                        self.asso_rule.append(b)

horz_data = pd.read_csv('horz_data.csv')

freqs = []

LVL = 1


def vertical_data_transform(horz_data,min_supp):
    vertical_data = {}
    for index, row in horz_data.iterrows():
        for items in row["items"]:
            if items == ",":
                continue
            key = (items,)

            if key not in vertical_data:
                vertical_data[key] = itemset(key)

            vertical_data[key].trans_id.add(row.TiD)
    prune_vertical_data(vertical_data,min_supp)
    freqs.append(vertical_data)
    return vertical_data

def prune_vertical_data(vertical_data,min_supp):
    to_be_removed = []
    for x , y in vertical_data.items() :
        if len(y.trans_id) < min_supp:
            to_be_removed.append(x)
    for x in to_be_removed:
        del vertical_data[x]



def ECLAT(horz_data, min_supp , min_conf ):
    global LVL
    vertical_data = vertical_data_transform(horz_data,min_supp)
    while True:
        # print("loop", LVL, len(freqs))
        map_level = {}
        k = LVL - 1
        for items1, tr1 in freqs[k].items():
            for items2, tr2 in freqs[k].items():
                merge = True
                if items1 == items2:
                    continue
                for a in range(k):
                    if items1[a] != items2[a]:
                        merge = False
                if not merge:
                    continue
                temp = tr1.trans_id & tr2.trans_id
                # print(temp)
                temp1 = set(items1)
                temp2 = set(items2)
                new_itemset = sorted(temp1 | temp2)
                new_itemset = tuple(new_itemset)
                if new_itemset not in map_level:
                    map_level[new_itemset] = itemset(new_itemset)
                map_level[new_itemset].trans_id.update(temp)
        if not map_level:
            break
        prune_vertical_data(map_level,min_supp)
        LVL += 1
        freqs.append(map_level)
    for j in freqs:
        if j == freqs[0] :
            continue
        for z , y in j.items():
            y.get_association_rules(min_conf)

ECLAT(horz_data,2,0.6)
for x in freqs:
    for ana, inta in x.items():
        print(ana)
        print(inta.trans_id)
    for z in inta.asso_rule:
        print(z.right , "---->", z.left)
        print("confidence : ", z.conf)
        print("lift : ", z.lift)



