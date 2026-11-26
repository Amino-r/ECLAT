import pandas as pd

class a_rule:
    def __init__(self, left, right):
        self.left = set(left)
        self.right = set(right)
        intersect = self.left | self.right
        left_supp = len(freqs[len(self.left)-1][tuple(sorted(self.left))].trans_id)
        right_supp = len(freqs[len(self.right)-1][tuple(sorted(self.right))].trans_id)
        intersection_supp = len(freqs[len(intersect)-1][tuple(sorted(intersect))].trans_id)
        self.conf = intersection_supp / left_supp
        self.lift = self.conf / (right_supp/len(horz_data))


class c_itemset:
    def __init__(self, item):
        self.item_tid = list(item)
        self.trans_id = set()
        self.asso_rule = []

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
        for size in range(1,n):
            for item in self.item_tid:
                subsets = self.get_subsets(item, size)
                for subset in subsets:
                    left = set(subset)
                    right = set(self.item_tid) - left
                    a = a_rule(left, right)
                    if a.conf >= min_conf:
                        self.asso_rule.append(a)

freqs = []

def vertical_data_transform(horz_data, min_supp):
    vertical_data = {}
    for index, row in horz_data.iterrows():
        items_list = row["items"]

        if isinstance(items_list, str):
            items_list = items_list.split(",")

        for item in items_list:
            item = item.strip().upper()
            if item == "":
                continue
            key = (item,)

            if key not in vertical_data:
                temp = set(key)
                vertical_data[key] = c_itemset(temp)

            vertical_data[key].trans_id.add(row.TiD)
    prune_vertical_data(vertical_data, min_supp)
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
    freqs.clear()
    LVL = 1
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
                    map_level[new_itemset] = c_itemset(new_itemset)
                map_level[new_itemset].trans_id.update(temp)
        if not map_level:
            break
        prune_vertical_data(map_level,min_supp)
        if not map_level:
            break
        LVL += 1
        freqs.append(map_level)
    for j in freqs:
        if j == freqs[0] :
            continue
        for z , y in j.items():
            y.get_association_rules(min_conf)

data_name = input("Enter data path: ")
horz_data = pd.read_excel(data_name)
min_supp = int(input("Enter minimum support: "))
min_conf = float(input("Enter minimum confidence: "))
ECLAT(horz_data,min_supp,min_conf)
while True:
        print("\n---------- Menu ----------")
        print("1. View all tables")
        print("2. Check itemset frequency (support & transactions)")
        print("3. View strong association rules for an itemset")
        print("4. Check if an association rule is strong (confidence , lift , dependency)")
        print("5. Change minimum support or confidence")
        print("6. View all strong association rules")
        print("7. Exit")
        choice = input("Enter choice: ").strip()

        match choice:
            case "1":
                level = 1
                for table in freqs:
                    print("level = " , level)
                    print("----------------------------")
                    for itemset , objs in table.items():
                        print("|",itemset , "|" , objs.trans_id, "|")
                        print("----------------------------")
                    print("\n")
                    level += 1

            case "2":
                itemset = input("Enter itemset: ")
                itemset = itemset.upper()
                itemset = set(itemset)
                itemset = sorted(itemset)
                print("Itemset = ", itemset)
                itemset = tuple(itemset)
                if itemset not in freqs[len(itemset)-1]:
                    print("Itemset not frequent")
                else:
                    print("support = " ,len(freqs[len(itemset)-1][itemset].trans_id))
                    print("Transactions = ", freqs[len(itemset)-1][itemset].trans_id)

            case "3":
                itemset = input("Enter itemset: ")
                itemset = itemset.upper()
                itemset = set(itemset)
                itemset = sorted(itemset)
                print("Itemset = ", itemset)
                itemset = tuple(itemset)
                if itemset not in freqs[len(itemset) - 1]:
                   print("Itemset not frequent")
                else:
                   for rule in freqs[len(itemset)-1][itemset].asso_rule:
                       print(rule.left, "---->", rule.right)
                       print("confidence = ", rule.conf)
                       print("lift = ", rule.lift)

            case "4":
                left = input("Enter left side: ")
                right = input("Enter right side: ")
                left = set(left.upper())
                right = set(right.upper())
                intersect = left | right
                intersect = sorted(intersect)
                intersect = tuple(intersect)
                if intersect not in freqs[len(intersect) - 1]:
                   print("doesnt exist")
                else:
                    for rule in freqs[len(intersect)-1][intersect].asso_rule:
                        if rule.left == left and rule.right == right:
                            print(left , "--->" , right)
                            print("confidence = ", rule.conf)
                            print("lift =  ", rule.lift)
                            if rule.lift > 1:
                                print("dependent and positive correlated")
                            if rule.lift < 1:
                                print("dependent and negative correlated")
                            if rule.lift == 1:
                                print("Independent")

            case "5":
                new_supp = int(input("Enter new support: "))
                new_conf = float(input("Enter new confidence: "))
                ECLAT(horz_data,new_supp,new_conf)
                print("\n ####DONE####")

            case "6":
                for i in range(1 , len(freqs)-1):
                    for j , z in freqs[i].items():
                        for rule in z.asso_rule:
                            print(rule.left, "---->", rule.right)
                            print("confidence = ", rule.conf)
                            print("lift =  ", rule.lift)
                            if rule.lift > 1:
                                print("dependent and positive correlated")
                            if rule.lift < 1:
                                print("dependent and negative correlated")
                            if rule.lift == 1:
                                print("Independent")

            case "7":
                break
