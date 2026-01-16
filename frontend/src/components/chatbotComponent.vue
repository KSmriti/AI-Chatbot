<template>
  <h1 class="heading">AI Tutor welcomes you! Happy Learning.</h1>
  <div class="chat-container">
    <div v-for="(msg, index) in messages" :key="index" :class="msg.sender">
      {{ msg.text }}
    </div>
    <input v-model="userInput" placeholder="Type your message..." />
    <button @click="sendMessage">Send</button>
  </div>
</template>

<script>
import axios from "axios";

export default {
  data() {
    return {
      userInput: "",
      messages: [],
    };
  },
  methods: {
    async sendMessage() {
      if (!this.userInput.trim()) return;

      // Add user's message to chat
      this.messages.push({ text: this.userInput, sender: "user" });

      try {
        const response = await axios.post(
          "http://127.0.0.1:5000/chat", // Flask API endpoint
          { message: this.userInput }, // Send JSON data
          { headers: { "Content-Type": "application/json" } } // Set correct headers
        );

        // Add chatbot response to chat
        this.messages.push({ text: response.data.response, sender: "bot" });

      } catch (error) {
        console.error("Error:", error);
      }

      this.userInput = ""; // Clear input field
    },
  },
};
</script>

<style>
body {
    display: flex;
    flex-direction: column;
    align-items: center; /* Centers content */
}

.heading {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  z-index: 1000;
  font-size: 24px; 
  font-weight: bold; 
  color: white; 
  background-color: #ff9800; 
  padding: 15px; 
  border-radius: 8px;
  box-shadow: 0px 4px 6px rgba(0, 0, 0, 0.2); 
  text-align: center; 
  margin: 20px auto; 
}

.chat-wrapper {
    margin-top: 60px; 
    display: flex;
    flex-direction: column;
    align-items: center;
    width: 100%;
}

.chat-container {
    width: 350px;
    min-height: 80px;
    background-color: white;
    padding: 10px;
    border-radius: 10px;
    margin-top: 80px; 
    box-shadow: 0px 4px 6px rgba(116, 115, 115, 0.2);
}

.user {
  text-align: right;
  background: rgb(31, 156, 251);
  color: black;
  padding: 8px;
  border-radius: 5px;
  margin-bottom: 5px;
}

.bot {
  text-align: left;
  background: gray;
  color: white;
  padding: 8px;
  border-radius: 5px;
  margin-bottom: 5px;
}

.input-container {
  display: flex;
  align-items: center;
  margin-top: 10px;
}

input {
  flex: 1;
  padding: 10px;
  border-radius: 5px;
  border: 1px solid #ccc;
}

button {
  background-color: black;
  color: white;
  border: none;
  padding: 10px 15px;
  margin-left: 10px;
  border-radius: 5px;
  cursor: pointer;
}

button:hover {
  background-color: #333;
}
</style>
