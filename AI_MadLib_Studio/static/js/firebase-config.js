// Import the functions you need from the SDKs you need
import { initializeApp } from "https://www.gstatic.com/firebasejs/10.8.0/firebase-app.js";
import { getAnalytics } from "https://www.gstatic.com/firebasejs/10.8.0/firebase-analytics.js";
import { getFirestore } from "https://www.gstatic.com/firebasejs/10.8.0/firebase-firestore.js";
import { getAuth, GoogleAuthProvider } from "https://www.gstatic.com/firebasejs/10.8.0/firebase-auth.js";

// Your web app's Firebase configuration
const firebaseConfig = {
  apiKey: "AIzaSyAePWVQCWqANsUZQ5jMquCxqOxQH2LMf88",
  authDomain: "aimadlebs.firebaseapp.com",
  projectId: "aimadlebs",
  storageBucket: "aimadlebs.firebasestorage.app",
  messagingSenderId: "546552796494",
  appId: "1:546552796494:web:e80efedc9374ed791eba1f",
  measurementId: "G-XVKDQ3QVCR"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);
const analytics = getAnalytics(app);
const db = getFirestore(app);
const auth = getAuth(app);
const googleProvider = new GoogleAuthProvider();

export { app, analytics, db, auth, googleProvider };
