# Week 2: NEAT 🧠🍄

> 🚧 **This README is incomplete.** I'll keep adding stuff as soon as it's ready and tested.
> For now, just follow along with whatever's here (and chill for a bit when you're done 😄).

>(And please read the entire README before asking doubts )

>Guys, all the Learning material including prompts and skills have been moved to LEARNING-MATERIAL/

>And the coding part sits in IMPLEMENTATION/. 
>This is the Learning-Materials README. After this, please visit the Implementation-README in /IMPLEMENTATION folder

---

Right. Week 2. **Now we cook.** 🔥

## Step 0: Neural networks 101 🧠

First, we'll understand **what a neural network is**, **what it does** and **how it works**.

We only need a **brief, intuitive** understanding here, not a deep one.

### 🎥 Videos to get started

1. **But what is a neural network?**
   https://youtu.be/aircAruvnKk

2. **Gradient descent, how neural networks learn**
   https://youtu.be/IHZwWFHWa-w





---

Now, To get ahead with this project, we have to read and understand the **NEAT algorithm** from the paper I've put in this folder.

There are **2 ways** of doing this.

---

## Option 1: Read the paper yourself (with Claude/GPT as backup)

**What to cover:**

| Part | What |
| --- | --- |
| Sections | **1, 2, 3.1–3.4** |
| Figures | **2, 3, 4** |

**How it goes:**

1. You open the paper and try reading it yourself first.
2. You ask AI for help, 'cause reading papers is hard and you'll get confused at a bunch of points.
3. AI makes it easier to understand, and then you re-read the paper.

Overall: dense, time-consuming and not so fun (kinda frustrating, ngl).

---

## Option 2: The 20/80 rule ⚡

If you believe that 80% of the understanding comes from 20% of the studying (or whatever the **Pareto principle** says ), then we've got a plan:

1. **Read the NEAT Primer** I uploaded.
2. **Use the Socratic Tutor:** https://github.com/janestreet/agent_skills.git

**What's gonna happen:**

- You give your AI (ChatGPT or Claude) this skill, and it turns into your tutor.
- It teaches you by **questioning you and making you think**, instead of just blandly explaining stuff.
- So with just 20% of the studying (the basics / first principles), the algorithm and its concepts get **drilled into your head** (80% of the understanding). [believe me it works !]

So, Go read the Primer.

It is a 17 pages long pdf, but dont get scared by that.
The actual content is not that much,its rather Easy. Trust me. 
Just that the large font and large spacing pushed the page-numbers up a bit : )

---

### 🧑‍🏫 How to use the SOCRATIC TUTOR

(in your favourite ai agent, like chatgpt go or claude pro: ) (chatgpt free works fine too. claude free requires more accounts :(    )


1. **Paste the contents of `SKILL.md`**, and add this line at the end:

   ```
   These are your tutoring rules. Don't start yet. Reply "OK" and wait for my next message.
   ```

   Press **Enter**.

2. **In the next message, attach the 3 `.md` files:**
   - NEAT Primer
   - Must-answer Question Bank
   - Model Solutions

   Then paste this after them:

   ```
   These are the reference files for the session. Don't start yet. Reply "OK" and wait.
   ```

   Press **Enter**.

3. **In the next message, Paste the contents of `prompt.md`** and press **Enter**. The session starts. 🚀

---

### ⚠️ Hit ChatGPT's "chat is full" limit? (Free users)
(if you are using claude free, follow the same steps in a new account)

Long tutor sessions can fill up a single chat. Nothing is lost if you save your progress first:

1. **Save regularly.** After each subskill (or whenever the chat feels long), type:

   ```
   save state
   ```

   Copy the block it gives you and keep it somewhere (a notes app is fine).

2. **When the chat fills up**, open a **new chat** and redo **steps 1 and 2** (paste `SKILL.md`, then attach the 3 files).

3. **Instead of a fresh start**, paste the contents of `prompt.md`, and add this at the end:

   ```
   Don't start from the beginning. resume from:
   <paste your saved block here>
   ```

   Press **Enter**. The tutor picks up from your next unasked question. ✅

💡 **Still filling up too fast?** In step 2, attach only the **Must-answer Question Bank** and **Model Solutions**, and leave out the NEAT Primer.

---

## 🏁 Finished learning? Implement the algorithm!

The time for reading is over — now we **code**. 💻⚡

Head over to the **Implementation-README** inside the `IMPLEMENTATION/` folder.

👉 **Go. Fast fast fast.** 🏃💨