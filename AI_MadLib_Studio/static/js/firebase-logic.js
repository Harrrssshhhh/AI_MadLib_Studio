import { db, auth, googleProvider } from './firebase-config.js';
import { collection, addDoc, getDocs, query, orderBy, deleteDoc, doc, setDoc, getDoc } from "https://www.gstatic.com/firebasejs/10.8.0/firebase-firestore.js";
import { createUserWithEmailAndPassword, signInWithEmailAndPassword, signOut, onAuthStateChanged, signInWithPopup } from "https://www.gstatic.com/firebasejs/10.8.0/firebase-auth.js";

// Login with Google (Direct Email Option)
export async function loginWithGoogle() {
    try {
        const result = await signInWithPopup(auth, googleProvider);
        const user = result.user;
        
        // Check if user exists in Firestore
        const userDoc = await getDoc(doc(db, "users", user.uid));
        
        if (!userDoc.exists()) {
            // First time Google login - default to student role
            await setDoc(doc(db, "users", user.uid), {
                name: user.displayName || "Google User",
                email: user.email,
                role: 'student',
                createdAt: new Date()
            });
            redirectBasedOnRole('student');
        } else {
            // Existing user
            const userData = userDoc.data();
            redirectBasedOnRole(userData.role);
        }
        return user;
    } catch (error) {
        console.error("Google Login Error:", error);
        throw error;
    }
}

// Register a new user and save their role in Firestore
export async function registerUser(email, password, name, role) {
    try {
        const userCredential = await createUserWithEmailAndPassword(auth, email, password);
        const user = userCredential.user;
        
        // Save user details in Firestore
        await setDoc(doc(db, "users", user.uid), {
            name: name,
            email: email,
            role: role, // 'student' or 'admin'
            createdAt: new Date()
        });
        
        console.log("User registered with role: ", role);
        redirectBasedOnRole(role);
        return user;
    } catch (error) {
        console.error("Error registering user:", error);
        throw error;
    }
}

// Login an existing user and redirect based on their role
export async function loginUser(email, password) {
    try {
        const userCredential = await signInWithEmailAndPassword(auth, email, password);
        const user = userCredential.user;
        
        // Fetch user role from Firestore
        const userDoc = await getDoc(doc(db, "users", user.uid));
        if (userDoc.exists()) {
            const userData = userDoc.data();
            redirectBasedOnRole(userData.role);
            return { user, role: userData.role };
        } else {
            throw new Error("User record not found in database.");
        }
    } catch (error) {
        console.error("Error logging in:", error);
        throw error;
    }
}

// Redirect helper
function redirectBasedOnRole(role) {
    if (role === 'admin') {
        window.location.href = '/admin_dashboard';
    } else {
        window.location.href = '/student_dashboard';
    }
}

// Logout
export async function logoutUser() {
    try {
        await signOut(auth);
        window.location.href = '/login';
    } catch (error) {
        console.error("Logout error:", error);
    }
}

// Check current user role and redirect if not authorized (client-side protection)
export async function checkAuthAndRedirect(requiredRole = null) {
    return new Promise((resolve) => {
        onAuthStateChanged(auth, async (user) => {
            if (!user) {
                if (window.location.pathname !== '/login' && window.location.pathname !== '/register') {
                    window.location.href = '/login';
                }
                resolve(null);
                return;
            }

            const userDoc = await getDoc(doc(db, "users", user.uid));
            if (userDoc.exists()) {
                const userData = userDoc.data();
                if (requiredRole && userData.role !== requiredRole) {
                    redirectBasedOnRole(userData.role);
                }
                resolve({ user, ...userData });
            } else {
                resolve(null);
            }
        });
    });
}

// Function to save a story to Firestore
export async function saveStoryToFirebase(story, name, genre) {
    try {
        const docRef = await addDoc(collection(db, "stories"), {
            story: story,
            name: name,
            genre: genre,
            timestamp: new Date(),
            userId: auth.currentUser ? auth.currentUser.uid : 'anonymous'
        });
        console.log("Story saved with ID: ", docRef.id);
        return docRef.id;
    } catch (e) {
        console.error("Error adding document: ", e);
        throw e;
    }
}

// Function to get all stories from Firestore
export async function getStoriesFromFirebase() {
    try {
        const q = query(collection(db, "stories"), orderBy("timestamp", "desc"));
        const querySnapshot = await getDocs(q);
        const stories = [];
        querySnapshot.forEach((doc) => {
            stories.push({ id: doc.id, ...doc.data() });
        });
        return stories;
    } catch (e) {
        console.error("Error getting documents: ", e);
        throw e;
    }
}

// Function to delete a story from Firestore
export async function deleteStoryFromFirebase(id) {
    try {
        await deleteDoc(doc(db, "stories", id));
        console.log("Story deleted with ID: ", id);
    } catch (e) {
        console.error("Error deleting document: ", e);
        throw e;
    }
}

// Function to get all users from Firestore (Admin only)
export async function getAllUsersFromFirebase() {
    try {
        const querySnapshot = await getDocs(collection(db, "users"));
        const users = [];
        querySnapshot.forEach((doc) => {
            users.push({ id: doc.id, ...doc.data() });
        });
        return users;
    } catch (e) {
        console.error("Error getting users:", e);
        throw e;
    }
}

// Make functions globally available if needed
window.saveStoryToFirebase = saveStoryToFirebase;
window.getStoriesFromFirebase = getStoriesFromFirebase;
window.deleteStoryFromFirebase = deleteStoryFromFirebase;
window.registerUser = registerUser;
window.loginUser = loginUser;
window.logoutUser = logoutUser;
window.checkAuthAndRedirect = checkAuthAndRedirect;
window.loginWithGoogle = loginWithGoogle;
window.getAllUsersFromFirebase = getAllUsersFromFirebase;

