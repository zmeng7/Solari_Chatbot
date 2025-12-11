import express from 'express';
import cors from 'cors';
import bodyParser from 'body-parser';
import axios from 'axios';
import fs from 'fs';

const app = express();
const PORT = 5000;

app.use(cors());
app.use(bodyParser.json());

app.post('/chat', async (req, res) => {
  const userMessage = req.body.message;

  // ✅ Check fixed keyword-based shortcut
  if (userMessage.includes('who are you')) {
    return res.json({
      response: "I am Solari AI chat bot, what can I do for you today?"
    });
  }

  try {
    // ✅ Read prompt.txt (load before each request)
    const systemPrompt = fs.readFileSync('./prompt.txt', 'utf-8');

    // ✅ Combine system prompt and user input into one full prompt
    const prompt = `${systemPrompt}\nUser question: ${userMessage}`;

    const response = await axios.post('http://localhost:11434/api/generate', {
      model: 'llama3',
      prompt: prompt,
      stream: false,
      options: {
        temperature: 0.4,
        max_tokens: 100
      }
    });

    res.json({ response: response.data.response });
  } catch (error) {
    console.error("❌ API call failed:", error.message);
    res.status(500).json({ response: "Ollama API Error: " + error.message });
  }
});

app.listen(PORT, () => {
  console.log(`✅ Ollama Web API is running at http://localhost:${PORT}`);
});
