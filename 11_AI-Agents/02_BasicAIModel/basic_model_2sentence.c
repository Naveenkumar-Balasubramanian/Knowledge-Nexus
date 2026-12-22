/*
 * basic_model_2sentence.c - the SHORT version: the same C program as basic_model.c, trained on only 2 sentences.
 * Use it when you have little time: 7 words, 9 training examples, 4 numbers per word, so every printed
 * table is short enough to follow with pen and paper. The code is the same as basic_model.c; only the data,
 * the default size (--dim 4) and the numbers in the comments differ. Only the C standard library is used.
 *
 *   Build (Linux / Ubuntu VM):  gcc -std=c99 -O2 -Wall -o basic_model_2sentence basic_model_2sentence.c -lm
 *   Build (Windows):            open basic-model-c-2Sentence.sln in Visual Studio and press Ctrl+F5
 *   Run:                        ./basic_model_2sentence              (the whole story)
 *                               ./basic_model_2sentence --explain    (one training step with every number)
 *                               ./basic_model_2sentence --epochs 50 --lr 0.3 --dim 4
 *
 * Read it side by side with basic_model_2sentence.py: the sections and the function names are the same.
 * How to read the comments:  "// ..." above a line explains the line(s) below it;
 *                            "// ..." at the end of a line explains that line.
 * One difference: Python's random numbers can't be reproduced in C, so this file has its own small
 * random generator. The starting numbers differ, but the model learns the same probabilities.
 */
#define _CRT_SECURE_NO_WARNINGS   // tells Visual Studio not to warn about standard functions such as strcpy and strtok
#include <ctype.h>                // tolower(): turns 'T' into 't'
#include <math.h>                 // exp(), log(), sqrt(), cos(): needed for softmax, the loss and random numbers
#include <stdint.h>               // uint64_t: an unsigned 64-bit integer, used by the random generator
#include <stdio.h>                // printf(): printing to the screen
#include <stdlib.h>               // qsort() (sorting), atoi() and atof() (text -> number)
#include <string.h>               // strcmp(), strcpy(), strtok(), strlen(): working with text

// Fixed sizes. C needs array sizes known in advance; these are comfortably bigger than what we use.
#define MAX_TOKENS 32             // at most 32 different words in the vocabulary (we have 7)
#define MAX_DIM 64                // at most 64 numbers per word (we use 4)
#define MAX_PAIRS 128             // at most 128 training examples (we have 9)
#define MAX_WORD 16               // a word can be at most 15 characters + the '\0' that ends every C string
#define MAX_SENT_TOKENS 16        // at most 16 tokens in one sentence
#define N_SENTENCES 2             // we have only 2 sentences
#define PI 3.14159265358979323846 // pi, for the random generator (M_PI is not standard C)

// ==================================================================================== 1. DATA
// The training data: an array of only 2 strings. This is EVERYTHING the model will ever "know".
static const char *SENTENCES[N_SENTENCES] = {
    "the car needs oil",                  // sentence 1: after "the" comes "car"
    "the driver checks the oil",          // sentence 2: after "the" comes "driver", and later "oil"
};                                        // end of the array. So after "the" there are 3 possible words: car, driver, oil
// A special token that marks "the sentence stops here". The model learns to predict it, so it knows when to stop.
static const char *END = "<end>";

// ==================================================================================== random numbers
// Python has random.Random(seed); C has no portable equivalent, so we write a tiny one (xorshift64*).
typedef struct { uint64_t state; } Rng;   // the whole generator is one 64-bit number that changes on every call

// Start the generator from a seed. The same seed always gives the same sequence of numbers.
static void rng_seed(Rng *r, uint64_t seed) {
    r->state = seed * 6364136223846793005ULL + 1442695040888963407ULL;   // mix the seed; the result is never 0
}

// A random number between 0 (included) and 1 (not included), like Python's random.random().
static double rng_uniform(Rng *r) {
    r->state ^= r->state >> 12;                    // xorshift step 1: mix the bits of the state ...
    r->state ^= r->state << 25;                    // ... step 2 ...
    r->state ^= r->state >> 27;                    // ... step 3
    uint64_t x = r->state * 2685821657736338717ULL; // scramble once more
    return (double)(x >> 11) / 9007199254740992.0; // keep the top 53 bits and divide by 2^53 -> a value in [0, 1)
}

// A random number from a bell curve (normal distribution) around `mean` with typical size `sd`, like random.gauss.
static double rng_gauss(Rng *r, double mean, double sd) {
    double u1 = rng_uniform(r);                    // first uniform number
    double u2 = rng_uniform(r);                    // second uniform number
    if (u1 < 1e-300) u1 = 1e-300;                  // log(0) is impossible, so never let u1 be exactly 0
    return mean + sd * sqrt(-2.0 * log(u1)) * cos(2.0 * PI * u2);   // Box-Muller formula: 2 uniforms -> 1 normal
}

// ==================================================================================== 2. TOKENIZER: text -> token ids
// The vocabulary: every distinct token, stored as text. vocab[1] is "car". V is how many there are.
static char vocab[MAX_TOKENS][MAX_WORD];  // 32 slots of up to 16 characters each
static int V = 0;                         // the number of slots actually used (7 after build_vocab)

// Split one sentence into word tokens and add the end token. Writes them into `tokens`, returns how many.
static int tokenize(const char *sentence, char tokens[][MAX_WORD]) {
    char buf[128];                                       // a copy of the sentence that we are allowed to change
    size_t i;                                            // position in the sentence
    for (i = 0; sentence[i] != '\0' && i < sizeof buf - 1; i++)   // copy character by character ...
        buf[i] = (char)tolower((unsigned char)sentence[i]);        // ... in lower case: "The" -> "the"
    buf[i] = '\0';                                       // every C string must end with '\0'
    int n = 0;                                           // how many tokens we found so far
    // strtok cuts the text at spaces: the first call gets the first word, the next calls (with NULL) the next words.
    for (char *w = strtok(buf, " "); w != NULL && n < MAX_SENT_TOKENS - 1; w = strtok(NULL, " ")) {
        strncpy(tokens[n], w, MAX_WORD - 1);             // copy the word into the token slot (at most 15 characters)
        tokens[n][MAX_WORD - 1] = '\0';                  // make sure it is ended, even if the word was too long
        n++;                                             // one more token
    }
    strcpy(tokens[n++], END);                            // add "<end>" as the last token, then count it
    return n;                                            // e.g. 5 for "the car needs oil" (+ <end>)
}

// Find the id of a word: its position in vocab. Returns -1 if the word is not in the vocabulary.
static int stoi(const char *word) {
    for (int i = 0; i < V; i++)                          // look at every vocabulary entry ...
        if (strcmp(vocab[i], word) == 0) return i;       // ... strcmp returns 0 when the two texts are equal
    return -1;                                           // not found
}

// qsort needs a function that compares two items; this one compares two words alphabetically.
static int cmp_words(const void *a, const void *b) {
    return strcmp((const char *)a, (const char *)b);     // < 0 if a comes first, 0 if equal, > 0 if b comes first
}

// Build the vocabulary: every distinct token gets a number (its id). Sorted, so the ids are always the same.
static void build_vocab(void) {
    char toks[MAX_SENT_TOKENS][MAX_WORD];                // room for the tokens of one sentence
    V = 0;                                               // start with an empty vocabulary
    for (int s = 0; s < N_SENTENCES; s++) {              // for every sentence ...
        int n = tokenize(SENTENCES[s], toks);            // ... split it into tokens
        for (int t = 0; t < n; t++)                      // for every token of that sentence:
            if (stoi(toks[t]) < 0 && V < MAX_TOKENS)     // if we have not seen it yet (and there is room) ...
                strcpy(vocab[V++], toks[t]);             // ... add it at the end and count it
    }
    qsort(vocab, (size_t)V, MAX_WORD, cmp_words);        // sort alphabetically: "<end>" first ('<' comes before 'a')
}

// ==================================================================================== 3. TRAINING DATA: (current, next) pairs
// The training examples. pairs[k][0] is the current word's id, pairs[k][1] the id of the word that follows it.
static int pairs[MAX_PAIRS][2];           // room for 128 examples
static int n_pairs = 0;                   // how many we have (9 after make_pairs)

// From "the car needs oil" we get the examples  the -> car,  car -> needs,  needs -> oil,  oil -> <end>.
static void make_pairs(void) {
    char toks[MAX_SENT_TOKENS][MAX_WORD];                // tokens of one sentence
    int ids[MAX_SENT_TOKENS];                            // the same tokens as ids
    n_pairs = 0;                                         // start with no examples
    for (int s = 0; s < N_SENTENCES; s++) {              // go through the 2 sentences one by one
        int n = tokenize(SENTENCES[s], toks);            // split into tokens
        for (int t = 0; t < n; t++) ids[t] = stoi(toks[t]);   // turn every token into its id, e.g. [6, 1, 4, 5, 0]
        for (int t = 0; t + 1 < n && n_pairs < MAX_PAIRS; t++) {   // every neighbour pair (t, t+1):
            pairs[n_pairs][0] = ids[t];                  // the current word ...
            pairs[n_pairs][1] = ids[t + 1];              // ... and the word right after it
            n_pairs++;                                   // one more example
        }
    }
}

// ==================================================================================== 4. MODEL: two tables of numbers
// The model is just two tables of numbers (plus their sizes). These numbers ARE the model.
typedef struct {
    double E[MAX_TOKENS][MAX_DIM];        // the EMBEDDING table: one row of `dim` numbers per token
    double W[MAX_DIM][MAX_TOKENS];        // the OUTPUT weights: turn a token's `dim` numbers into one score per token
    int dim;                              // how many numbers describe each token (4)
    int V;                                // how many tokens (7)
} Model;

// Fill both tables with small random numbers around 0 (typical size 0.5).
static void init_model(Model *m, int vocab_size, int dim, uint64_t seed) {
    Rng rnd;                                             // our own random generator ...
    rng_seed(&rnd, seed);                                // ... started from `seed`, so every run starts the same way
    m->dim = dim;                                        // remember the sizes inside the model
    m->V = vocab_size;
    for (int t = 0; t < vocab_size; t++)                 // for every token (row of E) ...
        for (int d = 0; d < dim; d++)                    // ... and every one of its numbers:
            m->E[t][d] = rng_gauss(&rnd, 0.0, 0.5);      // a random starting value
    for (int d = 0; d < dim; d++)                        // for every row of W ...
        for (int j = 0; j < vocab_size; j++)             // ... and every column:
            m->W[d][j] = rng_gauss(&rnd, 0.0, 0.5);      // a random starting value
}

// Softmax turns any list of scores into probabilities: all positive, adding up to 1. Result goes into `out`.
static void softmax(const double *scores, int n, double *out) {
    double top = scores[0];                              // find the biggest score ...
    for (int i = 1; i < n; i++) if (scores[i] > top) top = scores[i];   // ... (subtracting it avoids huge exp() values)
    double total = 0.0;                                  // running sum of the exp() values
    for (int i = 0; i < n; i++) {                        // for every score:
        out[i] = exp(scores[i] - top);                   // e^(score - top): always positive
        total += out[i];                                 // add it to the sum
    }
    for (int i = 0; i < n; i++) out[i] /= total;         // divide each by the sum, so together they are exactly 1
}

// The FORWARD pass = making a prediction for ONE token: fills `logits` (raw scores) and `probs` (probabilities).
static void forward(const Model *m, int token_id, double *logits, double *probs) {
    const double *e = m->E[token_id];                    // Step A (embedding lookup): the row of numbers for this token
    for (int j = 0; j < m->V; j++) {                     // Step B (scoring): for every possible next token j ...
        logits[j] = 0.0;                                 // ... start the score at 0 ...
        for (int d = 0; d < m->dim; d++)                 // ... and add up  e[d] * W[d][j]  over the 4 numbers
            logits[j] += e[d] * m->W[d][j];              // (this multiply-and-add is called a dot product)
    }
    softmax(logits, m->V, probs);                        // Step C: scores -> probabilities
}

// ==================================================================================== 5. TRAINING
// ONE training step on ONE example: predict, measure how wrong, find which way to change each number, change it a bit.
static double train_step(Model *m, int current, int target, double lr) {
    double logits[MAX_TOKENS], probs[MAX_TOKENS];        // room for the scores and probabilities
    forward(m, current, logits, probs);                  // 1. predict: the model's probabilities for the next word
    // 2. LOSS (cross-entropy) = -log(probability of the CORRECT word). 1.0 -> 0 (perfect), 0.1 -> 2.3 (bad).
    double p = probs[target] > 1e-12 ? probs[target] : 1e-12;   // never exactly 0, because log(0) is impossible
    double loss = -log(p);                               // the loss of this one example

    // 3. GRADIENT of the loss for each score: probability for every wrong word, probability - 1 for the correct word.
    double dlogits[MAX_TOKENS];                          // one gradient per possible next word
    for (int j = 0; j < m->V; j++) dlogits[j] = probs[j];   // copy the probabilities ...
    dlogits[target] -= 1.0;                              // ... and subtract 1 at the correct word ("raise this score")
    // 4. BACKPROPAGATION: how should each of the token's embedding numbers change?  de[d] = sum over j of W[d][j]*dlogits[j]
    double de[MAX_DIM];                                  // one gradient per embedding number
    for (int d = 0; d < m->dim; d++) {                   // for each embedding position d:
        de[d] = 0.0;                                     // start at 0 ...
        for (int j = 0; j < m->V; j++) de[d] += m->W[d][j] * dlogits[j];   // ... and add up over all 7 tokens
    }
    // 5. UPDATE W (gradient descent): move every weight a small step AGAINST its gradient.
    const double *e = m->E[current];                     // the current token's embedding (still the old values)
    for (int d = 0; d < m->dim; d++)                     // for every row of W ...
        for (int j = 0; j < m->V; j++)                   // ... and every column:
            m->W[d][j] -= lr * e[d] * dlogits[j];        // gradient of W[d][j] is e[d] * dlogits[j]; step = lr * gradient
    // 6. UPDATE the embedding of the current word in the same way (only its own row changes).
    for (int d = 0; d < m->dim; d++)                     // for each of its numbers:
        m->E[current][d] -= lr * de[d];                  // move it a small step against its gradient
    return loss;                                         // report how wrong the prediction was (before this update)
}

// The TRAINING LOOP: repeat train_step over all examples, many times (one pass = one EPOCH). Returns the last average loss.
static double train(Model *m, int epochs, double lr, uint64_t seed, int log_every, int verbose) {
    Rng rnd;                                             // random generator used only for shuffling
    rng_seed(&rnd, seed);                                // started from `seed`
    int order[MAX_PAIRS];                                // the order in which we visit the examples
    for (int k = 0; k < n_pairs; k++) order[k] = k;      // start with 0, 1, 2, ..., 23
    double avg = 0.0;                                    // average loss of the latest epoch
    for (int epoch = 1; epoch <= epochs; epoch++) {      // epoch = 1, 2, 3, ... up to `epochs`
        // LEARNING-RATE DECAY: the step starts at `lr` (0.3) and shrinks steadily to 3 % (0.009) at the end.
        double step_lr = lr * (1.0 - 0.97 * (double)(epoch - 1) / (double)epochs);
        for (int k = n_pairs - 1; k > 0; k--) {          // SHUFFLE (Fisher-Yates): from the last position backwards ...
            int j = (int)(rng_uniform(&rnd) * (k + 1));  // ... pick a random position 0..k ...
            int tmp = order[k]; order[k] = order[j]; order[j] = tmp;   // ... and swap the two entries
        }
        double total = 0.0;                              // sum of the losses of this epoch
        for (int k = 0; k < n_pairs; k++)                // one training step on every example, in the shuffled order
            total += train_step(m, pairs[order[k]][0], pairs[order[k]][1], step_lr);
        avg = total / n_pairs;                           // average loss of this epoch
        if (verbose && (epoch == 1 || epoch % log_every == 0))   // print on the first epoch and every `log_every` epochs
            printf("  epoch %4d   learning rate %.3f   average loss %.3f\n", epoch, step_lr, avg);   // %4d = width 4, %.3f = 3 decimals
    }
    return avg;                                          // the average loss of the final epoch
}

// The lowest average loss that ANY next-word model could reach on these pairs (used to judge how good training was).
static double best_possible_loss(void) {
    double sum = 0.0;                                    // sum of -log(true share) over all examples
    for (int k = 0; k < n_pairs; k++) {                  // for every example (current -> next):
        int same_pair = 0, same_first = 0;               // counters
        for (int q = 0; q < n_pairs; q++) {              // count over all examples ...
            if (pairs[q][0] == pairs[k][0]) same_first++;                          // ... how often this current word appears
            if (pairs[q][0] == pairs[k][0] && pairs[q][1] == pairs[k][1]) same_pair++;   // ... and how often this exact pair
        }
        sum += -log((double)same_pair / same_first);     // a perfect model gives the true share, e.g. 1/3 for (the, car)
    }
    return sum / n_pairs;                                // average over the 9 examples
}

// ==================================================================================== 6. INFERENCE: use the trained model
// The model's probabilities after `word`: fills `idx` with token ids sorted by probability (highest first).
static void next_word_table(const Model *m, const char *word, int *idx, double *probs) {
    double logits[MAX_TOKENS];                           // room for the scores
    forward(m, stoi(word), logits, probs);               // predict the next word
    for (int j = 0; j < m->V; j++) idx[j] = j;           // start with ids 0, 1, 2, ...
    for (int a = 0; a < m->V; a++)                       // simple selection sort: for each position a ...
        for (int b = a + 1; b < m->V; b++)               // ... look at every later position b ...
            if (probs[idx[b]] > probs[idx[a]]) { int t = idx[a]; idx[a] = idx[b]; idx[b] = t; }   // ... and swap if b is more likely
}

// Print "word NN%, word NN%, ..." for the `top` most likely next words after `word`.
static void print_top(const Model *m, const char *word, int top) {
    int idx[MAX_TOKENS];                                 // sorted ids
    double probs[MAX_TOKENS];                            // probabilities
    next_word_table(m, word, idx, probs);                // fill both
    for (int k = 0; k < top; k++)                        // for the first `top` entries:
        printf("%s%s %.0f%%", k ? ", " : "", vocab[idx[k]], probs[idx[k]] * 100.0);   // ", " between entries; %% prints a %
    printf("\n");                                        // end the line
}

// GENERATION: write a new sentence one word at a time, feeding each predicted word back in. Result goes into `out`.
//   greedy = 1: always the most likely word;  greedy = 0: roll a weighted dice;  temperature: how bold the dice is.
static void generate(const Model *m, const char *start, int max_words, int greedy, double temperature,
                     uint64_t seed, char *out, size_t out_size) {   // (the parameter list continues here)
    Rng rnd;                                             // the "dice" used when greedy is 0
    rng_seed(&rnd, seed);                                // started from `seed`, so the same seed gives the same sentence
    double logits[MAX_TOKENS], probs[MAX_TOKENS];        // room for scores and probabilities
    snprintf(out, out_size, "%s", start);                // the sentence so far: just the first word
    int current = stoi(start);                           // the id of the word we predict from
    for (int w = 0; w < max_words; w++) {                // at most `max_words` more words (so it always stops)
        forward(m, current, logits, probs);              // inference: scores for every possible next word
        for (int j = 0; j < m->V; j++) logits[j] /= temperature;   // temperature: < 1 sharper, > 1 flatter
        softmax(logits, m->V, probs);                    // scores -> probabilities
        if (greedy) {                                    // greedy decoding:
            current = 0;                                 // start with id 0 ...
            for (int j = 1; j < m->V; j++) if (probs[j] > probs[current]) current = j;   // ... keep the most likely id
        } else {                                         // sampling:
            double u = rng_uniform(&rnd), acc = 0.0;     // a random number in [0, 1), and a running total
            current = m->V - 1;                          // fallback: the last id (only used if rounding leaves u unmatched)
            for (int j = 0; j < m->V; j++) {             // walk through the probabilities ...
                acc += probs[j];                         // ... adding them up ...
                if (u < acc) { current = j; break; }     // ... the first id where the total passes u is chosen
            }
        }
        if (strcmp(vocab[current], END) == 0) break;     // the model predicted "<end>": the sentence is finished
        size_t len = strlen(out);                        // where the sentence currently ends
        snprintf(out + len, out_size - len, " %s", vocab[current]);   // append a space and the chosen word
    }
}

// ==================================================================================== the full story, printed step by step
// A line of 70 '=' characters, used as a separator (Python writes this as "=" * 70).
static const char *LINE = "======================================================================";

// Runs everything in order and prints each part, exactly like main() in basic_model_2sentence.py.
static void story(int epochs, double lr, int dim) {
    printf("%s \n1. DATA: the 2 sentences the model learns from\n%s\n", LINE, LINE);   // heading of part 1
    for (int s = 0; s < N_SENTENCES; s++) printf("    %s\n", SENTENCES[s]);           // print each training sentence

    build_vocab();                                       // build the vocabulary (7 tokens)
    printf("\n%s \n2. TOKENS: every word gets an id\n%s\n", LINE, LINE);              // heading of part 2
    printf("   vocabulary:");                            // show "0=<end>  1=a  2=car ..."
    for (int i = 0; i < V; i++) printf("%s%d=%s", i ? "  " : " ", i, vocab[i]);       // two spaces between entries
    printf("\n");                                        // end the line
    char toks[MAX_SENT_TOKENS][MAX_WORD];                // tokens of sentence 1
    int n = tokenize(SENTENCES[0], toks);                // split sentence 1
    printf("   '%s' -> [", SENTENCES[0]);                // the sentence as text ...
    for (int t = 0; t < n; t++) printf("%s'%s'", t ? ", " : "", toks[t]);   // ... as tokens, written like a Python list
    printf("] -> [");                                    // ... and as ids:
    for (int t = 0; t < n; t++) printf("%s%d", t ? ", " : "", stoi(toks[t]));   // e.g. [6, 1, 4, 5, 0]
    printf("]\n");                                       // end the line

    make_pairs();                                        // build the 9 training examples
    printf("\n%s \n3. TRAINING EXAMPLES: %d pairs of (word -> next word)\n%s\n", LINE, n_pairs, LINE);   // heading of part 3
    printf("   ");                                       // indent
    for (int k = 0; k < 6; k++) printf("%s -> %s,  ", vocab[pairs[k][0]], vocab[pairs[k][1]]);   // the first 6 pairs as words
    printf("...\n");                                     // there are more

    static Model model;                                  // the model ("static" keeps this big struct off the small stack)
    init_model(&model, V, dim, 42);                      // create it with random numbers (seed 42)
    printf("\n%s \n4. MODEL: %d words x %d numbers (E) + %d x %d numbers (W) = %d parameters, all random\n%s\n",
           LINE, V, dim, dim, V, V * dim * 2, LINE);     // heading of part 4 with the parameter count (56)
    printf("   before training, after 'the' it guesses: ");   // what does the random model guess after "the"?
    print_top(&model, "the", 4);                         // its top 4 guesses

    printf("\n%s \n5. TRAINING: %d epochs, learning rate %g shrinking to %.3f\n%s\n", LINE, epochs, lr, lr * 0.03, LINE);   // heading of part 5
    printf("   a random guess has loss ln(%d) = %.3f; the best possible on this data is %.3f\n",
           V, log((double)V), best_possible_loss()); // the two reference points: 1.946 and 0.366
    train(&model, epochs, lr, 0, 50, 1);                 // TRAIN: this changes the numbers inside `model`

    printf("\n%s \n6. INFERENCE: what has it learned?\n%s\n", LINE, LINE);            // heading of part 6
    const char *words[] = {"the", "car", "checks", "oil"};   // the words we want to look at
    for (int w = 0; w < 4; w++) {                        // for each of them:
        printf("   after '%s': ", words[w]);             // the label ...
        print_top(&model, words[w], 4);                  // ... and the top 4 predicted next words
    }
    char sentence[256];                                  // room for a generated sentence
    generate(&model, "the", 10, 1, 1.0, 0, sentence, sizeof sentence);   // greedy: always the most likely word
    printf("\n   greedy (always the top word):   %s\n", sentence);
    const int seeds[] = {2, 7, 1, 0};                     // dice seeds chosen to show both real sentences and invented ones
    for (int k = 0; k < 4; k++) {                        // four sentences by sampling
        int seed = seeds[k];                             // the dice seed for this sentence
        generate(&model, "the", 10, 0, 1.0, (uint64_t)seed, sentence, sizeof sentence);   // sampling
        printf("   sampled (dice roll, seed %2d):   %s\n", seed, sentence);
    }
}

// Prints ONE training step in full detail, on the example "the -> car", so you can follow every number by hand.
static void explain_one_step(void) {
    build_vocab();                                       // same vocabulary as always
    static Model model;                                  // a fresh, untrained model ...
    init_model(&model, V, 4, 42);                        // ... with 4 numbers per word
    int cur = stoi("the"), tgt = stoi("car");            // the example: current word "the" (id 6), correct answer "car" (id 1)
    double logits[MAX_TOKENS], probs[MAX_TOKENS];        // room for scores and probabilities
    forward(&model, cur, logits, probs);                 // the prediction BEFORE learning
    printf("Example: current word 'the' (id %d), correct next word 'car' (id %d)\n\n", cur, tgt);   // say which example we use
    printf("A. embedding of 'the' (4 numbers): [");      // A: the 4 numbers of "the"
    for (int d = 0; d < 4; d++) printf("%s%.3f", d ? ", " : "", model.E[cur][d]);   // rounded to 3 decimals
    printf("]\n");                                       // end the line
    printf("B. scores (logits) = embedding x W, one per word:\n");   // heading for the 7 scores
    for (int j = 0; j < V; j++) printf("     %7s: %+.3f\n", vocab[j], logits[j]);   // %7s = right-aligned in 7, %+.3f = sign + 3 decimals
    printf("C. softmax -> probabilities:\n");            // heading for the 7 probabilities
    for (int j = 0; j < V; j++)                          // one line per word, the correct one marked
        printf("     %7s: %5.1f%%%s\n", vocab[j], probs[j] * 100.0, j == tgt ? "   <- correct answer" : "");
    double before = probs[tgt];                          // remember P(car) before learning, to compare in step F
    double loss = -log(before);                          // D: the loss, exactly as in train_step
    printf("D. loss = -ln(P(car)) = -ln(%.3f) = %.3f\n", probs[tgt], loss);   // show the calculation with the real numbers
    printf("E. gradient of the scores = probabilities, minus 1 at the correct word:\n      ");   // heading for the gradient
    for (int j = 0; j < V; j++) printf("%s%s %+.3f", j ? ", " : "", vocab[j], probs[j] - (j == tgt ? 1.0 : 0.0));   // p, or p - 1
    printf("\n");                                        // end the line
    train_step(&model, cur, tgt, 0.3);                   // F: do the real update (backprop + gradient descent)
    forward(&model, cur, logits, probs);                 // predict again with the updated numbers
    printf("F. after one update (learning rate 0.3): P(car | the) went from %.1f%% to %.1f%%\n",
           before * 100.0, probs[tgt] * 100.0);         // the old and the new probability of "car", in percent
    printf("   Training is just this step, repeated for every example, hundreds of times.\n");   // the key message
}

// main() is where every C program starts. argc = how many words were typed, argv = those words.
int main(int argc, char **argv) {
    int epochs = 300, dim = 4, explain = 0;              // default settings (same as the Python version)
    double lr = 0.3;                                     // default starting learning rate
    for (int i = 1; i < argc; i++) {                     // read the options one by one (argv[0] is the program name)
        if (strcmp(argv[i], "--explain") == 0) explain = 1;                     // --explain: show one step in detail
        else if (strcmp(argv[i], "--epochs") == 0 && i + 1 < argc) epochs = atoi(argv[++i]);   // --epochs N
        else if (strcmp(argv[i], "--lr") == 0 && i + 1 < argc) lr = atof(argv[++i]);           // --lr X
        else if (strcmp(argv[i], "--dim") == 0 && i + 1 < argc) dim = atoi(argv[++i]);          // --dim N
        else { printf("unknown option %s\n", argv[i]); return 1; }              // anything else: stop with an error
    }
    if (dim < 1 || dim > MAX_DIM || epochs < 1) {        // protect the fixed-size arrays from bad values
        printf("--dim must be 1..%d and --epochs at least 1\n", MAX_DIM);       // explain what is allowed
        return 1;                                        // a non-zero return value means "failed"
    }
    if (explain) explain_one_step();                     // either the detailed single step ...
    else story(epochs, lr, dim);                         // ... or the whole story
    return 0;                                            // 0 means "finished without errors"
}
