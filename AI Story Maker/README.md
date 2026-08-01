# 📚 AI Story Maker
The **AI Story Maker** is an iterative long‑form writing system that generates complete books in small, medium, or large portions while maintaining plot continuity, storing characters and symbols, and exporting the final manuscript to `.txt`.

---

## ✨ Features
- **Iterative Book Generation**  
  Create stories in configurable portions (small, medium, large) for controlled pacing.

- **Character & Symbol Memory**  
  Stores characters, symbols, and narrative elements to maintain consistency across chapters.

- **TXT Export**  
  Automatically saves the final book as a `.txt` file for easy reading and distribution.

---

## 🛠 In Development
- **Plot Point Tracking**  
  Keeps track of previous and current plot points to reduce drift and contradictions.

- **Paragraph Context Buffer**  
  Retains the last three paragraphs to stabilize tone, pacing, and continuity.

---

## 🚧 Current Obstacles
See the full list of issues encountered during development:  
[obstacles.md](ca://s?q=Show_AI_Story_Maker_Obstacles)

Key challenges include:
- Context loss during long‑form generation  
- Repetitive loops and duplicated paragraphs  
- Infinite generation without stopping  
- Manual cleanup required for repeated lines

---

## 🔮 Future Improvements
Planned upgrades are documented here:  
[future_improvements.md](ca://s?q=Show_AI_Story_Maker_Future_Improvements)

Upcoming enhancements:
- Stronger model for better retention  
- More robust plot‑memory architecture  
- Improved stop‑conditions for generation  
- Chapter‑level coherence checks

---

## 🧠 How It Works
1. User provides a story prompt  
2. User selects a portion (small/medium/large)  
3. System stores characters, symbols, and plot points  
4. Last 3 paragraphs are cached for continuity  
5. Next portion is generated using all stored memory  
6. Final book is exported to `.txt`

This creates a stable, iterative writing loop that avoids typical LLM long‑form pitfalls.

---

## 📁 Project Structure
