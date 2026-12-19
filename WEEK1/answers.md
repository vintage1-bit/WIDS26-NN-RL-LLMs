# Week 1 Answers

## What happens with `MUTATION_RATE = 0`?

The algorithm gets stuck and never reaches "HELLO WORLD". Without mutation, no new characters are ever created. Crossover only shuffles what already exists in the first random population, and it copies whole halves, so the first 5 characters always move together and the last 6 always move together. The population quickly fills with copies of the same string (in my runs it dropped to 1 unique string), so there is no variety left to improve on. It stopped at only 2 to 4 correct letters out of 11 and printed "Did not converge".

## What happens with `MUTATION_RATE = 0.5`?

It gets close but still never finishes. About half of every child's characters are replaced with random ones, which destroys the good letters faster than selection can keep them. The population stays completely random (100 unique strings every generation), and the best string reached about 7 to 9 correct out of 11, never 11. It only holds its progress because the best string is copied unchanged into each new generation.

## Why?

Mutation is the only source of new genetic material, and crossover and selection can only work with what already exists. With too little mutation (0) the search freezes. With too much (0.5) it becomes a random search. A small rate like the default `0.01` gives the right balance: selection and crossover keep the good letters, and mutation occasionally fixes a wrong one. With `0.01` the target was found in about 60 to 135 generations in my test runs.