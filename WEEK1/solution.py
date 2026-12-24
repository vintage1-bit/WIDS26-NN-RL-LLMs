"""
MENTOR ONLY - full solution for hello_ga.py
"""

import random

TARGET = "HELLO WORLD"
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
POP_SIZE = 100
MUTATION_RATE = 0.01
MAX_GENERATIONS = 1000


def random_string():
    s = ""
    for i in range(len(TARGET)):
        s = s + random.choice(CHARS)
    return s


def fitness(s):
    score = 0
    for i in range(len(TARGET)):
        if s[i] == TARGET[i]:
            score = score + 1
    return score


def pick_parent(population):
    three = random.sample(population, 3)
    best = three[0]
    for s in three:
        if fitness(s) > fitness(best):
            best = s
    return best


def crossover(a, b):
    half = len(a) // 2
    return a[:half] + b[half:]


def mutate(s, rate=MUTATION_RATE):
    new = ""
    for c in s:
        if random.random() < rate:
            new = new + random.choice(CHARS)
        else:
            new = new + c
    return new


def main():
    population = []
    for i in range(POP_SIZE):
        population.append(random_string())

    for gen in range(MAX_GENERATIONS):
        best = population[0]
        for s in population:
            if fitness(s) > fitness(best):
                best = s

        print("Gen " + str(gen) + ":  " + best + "  (" + str(fitness(best)) + "/" + str(len(TARGET)) + ")")

        if fitness(best) == len(TARGET):
            print("Done!")
            return

        new_population = [best]
        while len(new_population) < POP_SIZE:
            mom = pick_parent(population)
            dad = pick_parent(population)
            child = mutate(crossover(mom, dad))
            new_population.append(child)

        population = new_population

    print("Did not converge")


if __name__ == "__main__":
    main()
