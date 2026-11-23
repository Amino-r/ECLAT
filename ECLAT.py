class a_rule:
    def __init__(self , right , left):
        if isinstance(right, set):
           self.right = right
        else:
            self.right = {}
        if isinstance(left, set):
            self.left = left
        else:
            self.left = {left}
        intersect = self.left.union(self.right)
        self.conf = len(freqs[len(self.right) -1][tuple(sorted(self.right))].trans_id) / len(freqs[len(intersect) -1][tuple(sorted(intersect))].trans_id)
        self.lift =  len(freqs[len(intersect) -1][tuple(sorted(intersect))].trans_id) / ((len(freqs[len(self.left) -1][tuple(sorted(self.left))].trans_id)) * len(freqs[len(self.right) -1][tuple(sorted(self.right))].trans_id))


class itemset:
    def __init__(self, item):
        if isinstance(item, (list, tuple, set)):
            self.item_tid = list(item)
        else:
            self.item_tid = [item]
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





import pandas as pd

horz_data = pd.read_csv('horz_data.csv')
horz_data.info()
print(horz_data.head())

freqs = []

LVL = 1
min_supp = 2


def vertical_data_transform(horz_data):
    vertical_data = {}
    for index, row in horz_data.iterrows():
        for items in row["items"]:
            if items == ",":
                continue
            key = (items,)

            if key not in vertical_data:
                x = itemset(key)
                x.add_trans_id(row.TiD)
                vertical_data[key] = x
            else:
                vertical_data[key].add_trans_id(row.TiD)

    for trans_id in horz_data["TiD"]:
        for item_row in horz_data["items"]:
            for n in item_row:
                if n == ",":
                    continue
                if n in vertical_data:
                    if min_supp > len(vertical_data[n].trans_id):
                        del vertical_data[n]
                        vertical_data.pop(n, None)
                # if n in vertical_data:
                #     print(vertical_data[n].trans_id, vertical_data[n].item_tid)
    return vertical_data


def ECLAT(horz_data):
    global LVL
    min_conf = 0.6
    loop = True
    vertical_data = vertical_data_transform(horz_data)
    freqs.append(vertical_data)
    map_level = {}
    for item1, t1 in vertical_data.items():
        for item2, t2 in vertical_data.items():
            if item1 == item2:
                continue
            # print(item1 ,t1.trans_id, item2 , t2.trans_id)
            temp = t1.trans_id & t2.trans_id
            # print(temp)
            if len(temp) >= min_supp:
                hnai = tuple(sorted(item1 + item2))
                # print(hnai)
                if hnai not in map_level:
                    map_level[hnai] = itemset(hnai)
                    map_level[hnai].add_trans_id(temp)
    freqs.append(map_level)
    LVL += 1
    while loop:
        print("loop", LVL, len(freqs))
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
                if len(temp) >= min_supp:
                    newitemset = tuple(set(items1) | set(items2))
                    newitemset = tuple(sorted(newitemset))
                    if newitemset not in map_level:
                        map_level[newitemset] = itemset(newitemset)
                        map_level[newitemset].add_trans_id(temp)
        if not map_level:
            break
        LVL += 1
        freqs.append(map_level)
    for j in freqs:
        if j == freqs[0] :
            continue
        for z , y in j.items():
            y.get_association_rules(min_conf)

ECLAT(horz_data)
for x in freqs:
    for ana, inta in x.items():
        print(ana)
        print(inta.trans_id)
        for y in inta.asso_rule:
            print(y.left , y.right , y.conf)



