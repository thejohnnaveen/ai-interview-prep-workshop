// =============================================
//   PLACEMENT COPILOT — script.js
//   Pure JavaScript — no libraries, no APIs
// =============================================

// ─────────────────────────────────────────────
//  TAB NAVIGATION
// ─────────────────────────────────────────────
function showTab(tabName) {
  // Hide all sections
  document.querySelectorAll('.tab-section').forEach(section => {
    section.classList.remove('active');
  });

  // Remove active from all tab buttons
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.classList.remove('active');
  });

  // Show selected section
  document.getElementById('tab-' + tabName).classList.add('active');

  // Mark the clicked button as active
  event.target.classList.add('active');
}


// ─────────────────────────────────────────────
//  SECTION 1: RESUME IMPROVER
// ─────────────────────────────────────────────

// Map of weak verbs/phrases → strong action verbs
const verbMap = {
  'worked on'        : 'developed',
  'helped with'      : 'contributed to',
  'helped'           : 'assisted',
  'did'              : 'executed',
  'was responsible for': 'led',
  'was in charge of' : 'managed',
  'took care of'     : 'oversaw',
  'made'             : 'built',
  'created'          : 'engineered',
  'tried to'         : 'aimed to',
  'worked with'      : 'collaborated with',
  'used'             : 'utilized',
  'looked at'        : 'analyzed',
  'fixed'            : 'resolved',
  'did research'     : 'conducted research on',
  'was involved in'  : 'participated in',
  'wrote'            : 'authored',
  'talked to'        : 'communicated with',
  'started'          : 'initiated',
  'got'              : 'obtained',
  'ran'              : 'executed',
  'helped make'      : 'contributed to building',
  'coded'            : 'implemented',
  'planned'          : 'designed',
  'put together'     : 'assembled',
  'was part of'      : 'collaborated as part of',
};

// Filler words to remove
const fillerWords = [
  /\bbasically\b/gi,
  /\bjust\b/gi,
  /\bvery\b/gi,
  /\breally\b/gi,
  /\bkind of\b/gi,
  /\bsort of\b/gi,
  /\bactually\b/gi,
  /\bpretty much\b/gi,
  /\ba lot of\b/gi,
  /\bthings\b/gi,
  /\bstuff\b/gi,
];

// Passive voice patterns → active equivalents
const passivePatterns = [
  { from: /was (given|assigned|tasked with)/gi, to: 'took on' },
  { from: /was (responsible for)/gi,            to: 'led' },
  { from: /was (involved in)/gi,                to: 'contributed to' },
  { from: /was (asked to)/gi,                   to: 'proactively' },
];

function improveResume() {
  const input = document.getElementById('resume-input').value.trim();

  if (!input) {
    alert('Please paste your resume text first!');
    return;
  }

  let improved = input;

  // Step 1: Replace weak verbs (case-insensitive)
  for (const [weak, strong] of Object.entries(verbMap)) {
    const regex = new RegExp('\\b' + escapeRegex(weak) + '\\b', 'gi');
    improved = improved.replace(regex, strong);
  }

  // Step 2: Fix passive voice
  for (const pattern of passivePatterns) {
    improved = improved.replace(pattern.from, pattern.to);
  }

  // Step 3: Remove filler words
  for (const filler of fillerWords) {
    improved = improved.replace(filler, '');
  }

  // Step 4: Clean up extra spaces
  improved = improved.replace(/  +/g, ' ').trim();

  // Step 5: Split into sentences and format as bullets
  const sentences = improved
    .split(/[.\n]+/)
    .map(s => s.trim())
    .filter(s => s.length > 10);

  const bulletPoints = sentences.map(sentence => {
    // Capitalize first letter
    const capitalized = sentence.charAt(0).toUpperCase() + sentence.slice(1);
    // Add period if missing
    const withPeriod = capitalized.endsWith('.') ? capitalized : capitalized + '.';
    return '• ' + withPeriod;
  });

  const result = bulletPoints.join('\n\n');

  // Display output
  document.getElementById('resume-result').textContent = result;
  document.getElementById('resume-output').classList.remove('hidden');

  // Scroll to output
  document.getElementById('resume-output').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// Helper: escape special regex characters
function escapeRegex(str) {
  return str.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}


// ─────────────────────────────────────────────
//  SECTION 2: JOB DESCRIPTION MATCHER
// ─────────────────────────────────────────────

// Comprehensive tech/skills keyword list
const techKeywords = [
  // Programming Languages
  'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'c', 'r', 'go',
  'golang', 'rust', 'kotlin', 'swift', 'php', 'ruby', 'scala', 'matlab',
  'perl', 'bash', 'shell', 'dart', 'lua',

  // Web
  'html', 'css', 'react', 'angular', 'vue', 'node', 'nodejs', 'express',
  'django', 'flask', 'fastapi', 'spring', 'rails', 'laravel', 'next',
  'nextjs', 'nuxt', 'gatsby', 'graphql', 'rest', 'api', 'restful',
  'bootstrap', 'tailwind', 'sass', 'webpack', 'vite', 'jquery',

  // Data Science & ML
  'machine learning', 'deep learning', 'neural network', 'nlp',
  'natural language processing', 'computer vision', 'ai', 'artificial intelligence',
  'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'sklearn',
  'pandas', 'numpy', 'matplotlib', 'seaborn', 'scipy', 'xgboost',
  'lightgbm', 'hugging face', 'transformers', 'bert', 'gpt',
  'regression', 'classification', 'clustering', 'reinforcement learning',
  'feature engineering', 'model deployment', 'mlops',

  // Data Engineering
  'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch',
  'kafka', 'spark', 'hadoop', 'airflow', 'dbt', 'etl', 'data pipeline',
  'data warehouse', 'snowflake', 'databricks', 'tableau', 'power bi',
  'looker', 'data studio',

  // Cloud & DevOps
  'aws', 'azure', 'gcp', 'google cloud', 'docker', 'kubernetes', 'k8s',
  'terraform', 'ansible', 'jenkins', 'github actions', 'ci/cd',
  'linux', 'unix', 'nginx', 'apache', 'microservices', 'serverless',

  // Tools & Version Control
  'git', 'github', 'gitlab', 'bitbucket', 'jira', 'confluence',
  'postman', 'swagger', 'figma', 'notion',

  // Soft Skills (common in JDs)
  'communication', 'teamwork', 'problem solving', 'leadership',
  'project management', 'agile', 'scrum', 'kanban', 'time management',
  'critical thinking', 'collaboration',

  // Concepts
  'data structures', 'algorithms', 'oop', 'object oriented', 'design patterns',
  'system design', 'database design', 'testing', 'unit testing',
  'debugging', 'code review', 'documentation',
];

function extractKeywords(text) {
  const lower = text.toLowerCase();
  const found = new Set();

  for (const keyword of techKeywords) {
    // Match whole word/phrase
    const escaped = keyword.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const regex = new RegExp('(?<![a-z])' + escaped + '(?![a-z])', 'i');
    if (regex.test(lower)) {
      found.add(keyword);
    }
  }

  return found;
}

function matchJD() {
  const resumeText = document.getElementById('matcher-resume').value.trim();
  const jdText     = document.getElementById('matcher-jd').value.trim();

  if (!resumeText || !jdText) {
    alert('Please paste both your resume and the job description!');
    return;
  }

  const resumeKeywords = extractKeywords(resumeText);
  const jdKeywords     = extractKeywords(jdText);

  if (jdKeywords.size === 0) {
    alert('No recognizable technical keywords found in the job description. Try adding more specific skills.');
    return;
  }

  // Find matched and missing skills
  const matched = [];
  const missing = [];

  for (const keyword of jdKeywords) {
    if (resumeKeywords.has(keyword)) {
      matched.push(keyword);
    } else {
      missing.push(keyword);
    }
  }

  // Calculate match percentage
  const percentage = Math.round((matched.length / jdKeywords.size) * 100);

  // Update score circle
  const scoreEl = document.getElementById('match-percentage');
  scoreEl.textContent = percentage + '%';

  // Update circle color via conic-gradient
  const circle = scoreEl.closest('.score-circle');
  const color  = percentage >= 70 ? '#2ecc71' :
                 percentage >= 40 ? '#f39c12' : '#e74c3c';
  circle.style.background = `conic-gradient(${color} ${percentage}%, #ede9ff ${percentage}%)`;
  scoreEl.style.color = color;

  // Render matched skills
  const matchedEl = document.getElementById('matched-skills');
  matchedEl.innerHTML = matched.length
    ? matched.map(s => `<span class="skill-tag matched">${capitalize(s)}</span>`).join('')
    : '<span style="color:#6b7280;font-size:0.85rem;">No matched skills found</span>';

  // Render missing skills
  const missingEl = document.getElementById('missing-skills');
  missingEl.innerHTML = missing.length
    ? missing.map(s => `<span class="skill-tag missing">${capitalize(s)}</span>`).join('')
    : '<span style="color:#16a34a;font-size:0.85rem;">Great! No missing skills 🎉</span>';

  // Generate suggestions
  const suggestionsEl = document.getElementById('jd-suggestions');
  suggestionsEl.innerHTML = generateSuggestions(missing, percentage);

  // Show output
  document.getElementById('matcher-output').classList.remove('hidden');
  document.getElementById('matcher-output').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function generateSuggestions(missingSkills, score) {
  const suggestions = [];

  if (score >= 80) {
    suggestions.push('Excellent match! Your resume aligns very well with this job description.');
    suggestions.push('Consider tailoring your bullet points to use the exact keywords from the JD.');
  } else if (score >= 50) {
    suggestions.push('Good start! Aim to add the missing skills to your resume or projects.');
    suggestions.push('Build a small project using the missing technologies to demonstrate hands-on experience.');
  } else {
    suggestions.push('Your resume needs significant additions before applying to this role.');
    suggestions.push('Focus on learning 2–3 of the most important missing skills first.');
  }

  if (missingSkills.length > 0) {
    const topMissing = missingSkills.slice(0, 4);
    suggestions.push(`Add these skills to your resume: ${topMissing.map(capitalize).join(', ')}.`);
    suggestions.push('Include these keywords naturally in your experience bullets and skills section.');
    suggestions.push('Take a free online course (Coursera, YouTube) to quickly learn missing tools.');
  }

  suggestions.push('Customize your resume summary/objective to match the job role specifically.');
  suggestions.push('Use the exact phrasing from the JD — ATS systems often look for exact matches.');

  return suggestions.map(s => `<li>${s}</li>`).join('');
}

function capitalize(str) {
  return str.charAt(0).toUpperCase() + str.slice(1);
}


// ─────────────────────────────────────────────
//  SECTION 3: INTERVIEW PREP GENERATOR
// ─────────────────────────────────────────────

const interviewData = {
  'ai-intern': {
    title: '🤖 AI Intern Interview Questions',
    questions: [
      {
        q: 'What is machine learning, and how is it different from traditional programming?',
        a: 'In traditional programming, we write explicit rules for the computer to follow. In machine learning, we feed data to an algorithm that learns patterns by itself and makes predictions without being explicitly programmed. For example, instead of writing rules to detect spam emails, an ML model learns from thousands of spam/non-spam examples. Key types include supervised learning (labelled data), unsupervised learning (unlabelled data), and reinforcement learning (reward-based).'
      },
      {
        q: 'Explain overfitting and how you would prevent it.',
        a: 'Overfitting happens when a model performs very well on training data but poorly on new/unseen data — it has "memorized" the training set instead of learning general patterns. Prevention techniques include: (1) Using more training data, (2) Cross-validation, (3) Regularization (L1/L2), (4) Dropout (for neural networks), (5) Pruning decision trees, (6) Early stopping during training, (7) Simplifying the model architecture.'
      },
      {
        q: 'What is the difference between supervised and unsupervised learning? Give examples.',
        a: 'Supervised learning uses labelled data — the model learns from input-output pairs. Examples: Email spam detection (spam/not spam), house price prediction, image classification. Unsupervised learning has no labels — the model finds hidden patterns. Examples: Customer segmentation (k-means clustering), anomaly detection, dimensionality reduction (PCA), recommendation systems (collaborative filtering).'
      },
      {
        q: 'What Python libraries have you used for AI/ML projects? Describe your experience.',
        a: 'Common libraries include: NumPy (numerical computing), Pandas (data manipulation), Matplotlib/Seaborn (visualization), Scikit-learn (classical ML algorithms), TensorFlow/PyTorch (deep learning), Keras (high-level neural network API), NLTK/spaCy (NLP). A strong answer would mention a specific project: "I built an image classifier using TensorFlow and Keras that achieved 92% accuracy on a custom dataset of 5,000 images."'
      },
      {
        q: 'How would you explain a neural network to a non-technical person?',
        a: 'Think of a neural network like the human brain. It has layers of "neurons" (nodes) connected to each other. The first layer takes in data (like pixel values of an image). Middle layers extract patterns — edges, shapes, features. The final layer gives an output (like "cat" or "dog"). Just like we learn by example, the network learns by adjusting the strength of connections (weights) based on mistakes, a process called backpropagation and gradient descent.'
      }
    ]
  },
  'data-science': {
    title: '📊 Data Science Intern Interview Questions',
    questions: [
      {
        q: 'Walk me through your typical data science project workflow.',
        a: 'A standard workflow follows these steps: (1) Problem Definition — understand the business objective. (2) Data Collection — gather data from databases, APIs, or CSV files. (3) Exploratory Data Analysis (EDA) — understand distributions, correlations, outliers using Pandas/Seaborn. (4) Data Preprocessing — handle missing values, encode categorical features, normalize data. (5) Feature Engineering — create meaningful new features. (6) Model Selection — compare algorithms. (7) Training & Evaluation — use metrics like accuracy, RMSE, F1-score. (8) Deployment — deploy model as API or dashboard.'
      },
      {
        q: 'What is the difference between a bar chart, histogram, and box plot? When do you use each?',
        a: 'Bar chart: compares discrete categories (e.g., sales per region). Histogram: shows distribution of a continuous variable (e.g., age distribution). Box plot: shows the five-number summary (min, Q1, median, Q3, max) and highlights outliers — great for comparing distributions across groups. Use histograms to see skewness/shape, box plots when you want to compare distributions or find outliers, and bar charts for category comparisons.'
      },
      {
        q: 'How do you handle missing data in a dataset?',
        a: 'There are several strategies: (1) Delete rows with missing values (if very few). (2) Mean/median imputation for numerical columns — use median if data is skewed. (3) Mode imputation for categorical columns. (4) Forward/backward fill for time series. (5) Predictive imputation — use a model (e.g., k-NN) to estimate missing values. (6) Flag the missingness — add a binary column indicating the value was missing. The choice depends on how much data is missing and whether missingness is random or systematic.'
      },
      {
        q: 'Explain the difference between precision and recall. When would you optimize for one over the other?',
        a: 'Precision = TP / (TP + FP) — of all predicted positives, how many are correct? Recall = TP / (TP + FN) — of all actual positives, how many did we catch? Optimize precision when false positives are costly (e.g., spam detection — don\'t mark real emails as spam). Optimize recall when false negatives are costly (e.g., cancer detection — don\'t miss actual cancer cases). The F1 score is the harmonic mean of both and is used when you want a balance.'
      },
      {
        q: 'What is SQL, and write a query to find the top 3 highest-paid employees per department.',
        a: 'SQL (Structured Query Language) is used to query relational databases. Answer:\n\nSELECT department, employee_name, salary\nFROM (\n  SELECT department, employee_name, salary,\n         ROW_NUMBER() OVER (PARTITION BY department ORDER BY salary DESC) AS rank\n  FROM employees\n) ranked\nWHERE rank <= 3;\n\nThis uses window functions to rank employees within each department by salary and returns only the top 3 per group.'
      }
    ]
  },
  'software-dev': {
    title: '💻 Software Developer Interview Questions',
    questions: [
      {
        q: 'Explain OOP concepts: Encapsulation, Inheritance, Polymorphism, and Abstraction.',
        a: 'Encapsulation: Bundling data (attributes) and methods together, hiding internal state. Example: A Car class hides engine details but exposes drive() method. Inheritance: A class can derive properties from a parent class. Example: ElectricCar extends Car. Polymorphism: Same method name behaves differently based on object type. Example: draw() works differently for Circle and Rectangle. Abstraction: Hiding complex implementation, exposing only necessary interface. Example: You use list.sort() without knowing the sorting algorithm.'
      },
      {
        q: 'What is the time complexity of common data structure operations? Why does it matter?',
        a: 'Time complexity tells us how performance scales with input size. Key complexities:\n• Array access: O(1) | search: O(n)\n• Linked list insertion at head: O(1) | search: O(n)\n• Hash map get/set: O(1) average\n• Binary search (sorted array): O(log n)\n• Sorting: O(n log n) for merge/quick sort\n• Binary search tree operations: O(log n) average\n\nIt matters because an O(n²) algorithm on 1 million items takes 10^12 operations — that\'s seconds vs. years.'
      },
      {
        q: 'Explain the difference between REST and GraphQL APIs.',
        a: 'REST (Representational State Transfer): Uses fixed endpoints (e.g., /users, /products). Each endpoint returns a fixed structure. May over-fetch (getting more data than needed) or under-fetch (needing multiple requests). Simple and widely used.\n\nGraphQL: Single endpoint (/graphql). Client specifies exactly what data it needs in the query. Eliminates over/under-fetching. More flexible but adds complexity. Better for complex, interconnected data like social networks. REST is better for simple CRUD applications; GraphQL shines in mobile apps where bandwidth matters.'
      },
      {
        q: 'How do you approach debugging a complex bug that you cannot reproduce locally?',
        a: 'Systematic approach: (1) Gather information — logs, error messages, stack traces, user reports. (2) Understand the context — what changed recently? (New deployment, environment difference.) (3) Add detailed logging around the suspected area. (4) Reproduce in staging using production-like data. (5) Use binary search debugging — narrow down which code path causes it. (6) Check environment differences (versions, config, OS). (7) Read error messages carefully — they often point to root cause. (8) Rubber duck debugging — explain the problem to someone else. Document findings for future.'
      },
      {
        q: 'What is Git branching strategy? Explain the feature branch workflow.',
        a: 'Git branching allows parallel development without affecting the main codebase. Feature Branch Workflow:\n1. Create a branch: git checkout -b feature/user-auth\n2. Develop and commit your changes on that branch\n3. Push to remote: git push origin feature/user-auth\n4. Create a Pull Request (PR) for code review\n5. After approval, merge to main branch\n6. Delete the feature branch\n\nOther strategies: Git Flow (main, develop, release, hotfix branches), GitHub Flow (simple — branch, PR, merge). Good commits are small, atomic, and have descriptive messages.'
      }
    ]
  },
  'frontend-dev': {
    title: '🎨 Frontend Developer Interview Questions',
    questions: [
      {
        q: 'Explain the difference between HTML, CSS, and JavaScript. How do they work together?',
        a: 'HTML (HyperText Markup Language): The structure/skeleton of a webpage. Defines elements like headings, paragraphs, images, buttons. CSS (Cascading Style Sheets): The visual styling — colors, fonts, layouts, animations. Gives the page its look and feel. JavaScript: The behavior/interactivity — handles user events (clicks, input), updates the DOM dynamically, fetches data from APIs. Together: HTML builds the structure, CSS makes it beautiful, JavaScript makes it interactive. Like a house: HTML is the walls/rooms, CSS is the paint/decor, JS is the electrical system.'
      },
      {
        q: 'What is the CSS Box Model? How does it affect layout?',
        a: 'Every HTML element is a rectangular box with four layers: (1) Content: The actual text, image, etc. (2) Padding: Space between content and the border (inside). (3) Border: The edge around the padding. (4) Margin: Space outside the border, separating from other elements.\n\nBy default, width = content width (box-sizing: content-box). Using box-sizing: border-box makes width include padding and border — makes layouts much more predictable. Understanding the box model is essential for debugging layout issues (unexpected spacing, overlapping elements).'
      },
      {
        q: 'What is the difference between Flexbox and CSS Grid? When do you use each?',
        a: 'Flexbox: One-dimensional layout — aligns items in a single row OR column. Best for: navigation bars, centering elements, card rows, button groups. Example: display: flex; justify-content: space-between;\n\nCSS Grid: Two-dimensional layout — controls both rows AND columns simultaneously. Best for: full page layouts, complex grids, magazine-style layouts. Example: display: grid; grid-template-columns: repeat(3, 1fr);\n\nRule of thumb: Use Flexbox for components, Grid for page-level layout. They can be combined — Grid for the page, Flexbox inside each grid cell.'
      },
      {
        q: 'What is the DOM? How does JavaScript interact with it?',
        a: 'DOM (Document Object Model): A tree-like representation of an HTML page in memory. Each HTML element becomes a "node" in the tree. The browser creates the DOM when it parses HTML.\n\nJavaScript can: Read elements (document.getElementById, querySelector), Modify content (element.textContent, innerHTML), Change styles (element.style.color), Add/remove elements (appendChild, remove()), Listen to events (addEventListener). Example: document.querySelector(\'#btn\').addEventListener(\'click\', () => { document.querySelector(\'#output\').textContent = \'Clicked!\'; }); This enables dynamic, interactive web pages without page reloads.'
      },
      {
        q: 'What is responsive design? How do you implement it?',
        a: 'Responsive design ensures a website looks and works well on all screen sizes — desktop, tablet, mobile. Implementation techniques:\n1. Meta viewport tag: <meta name="viewport" content="width=device-width, initial-scale=1">\n2. CSS Media Queries: @media (max-width: 768px) { /* mobile styles */ }\n3. Flexible layouts with Flexbox/Grid and percentage widths\n4. Fluid images: img { max-width: 100%; height: auto; }\n5. Mobile-first approach: design for mobile first, then add complexity for larger screens\n6. Use relative units (%, rem, em, vw/vh) instead of fixed pixels\n7. Test on real devices or browser DevTools device emulator'
      }
    ]
  }
};

function generateQuestions() {
  const roleKey = document.getElementById('role-select').value;

  if (!roleKey) {
    alert('Please select a role first!');
    return;
  }

  const data = interviewData[roleKey];
  const outputEl = document.getElementById('interview-output');
  const titleEl  = document.getElementById('interview-role-title');
  const listEl   = document.getElementById('questions-list');

  titleEl.textContent = data.title;

  listEl.innerHTML = data.questions.map((item, index) => `
    <div class="question-card" id="qcard-${index}">
      <div class="question-header" onclick="toggleAnswer(${index})">
        <div class="q-number">${index + 1}</div>
        <div class="q-text">${item.q}</div>
        <div class="q-toggle">+</div>
      </div>
      <div class="answer-area">
        <div class="answer-label">✓ Model Answer</div>
        <div class="answer-text">${item.a.replace(/\n/g, '<br>')}</div>
      </div>
    </div>
  `).join('');

  outputEl.classList.remove('hidden');
  outputEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function toggleAnswer(index) {
  const card = document.getElementById('qcard-' + index);
  card.classList.toggle('open');
}


// ─────────────────────────────────────────────
//  UTILITY: COPY OUTPUT
// ─────────────────────────────────────────────
function copyOutput(elementId) {
  const el = document.getElementById(elementId);
  const text = el.innerText || el.textContent;

  if (!text.trim()) {
    alert('Nothing to copy yet!');
    return;
  }

  // Use Clipboard API if available
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(() => {
      showCopyFeedback();
    }).catch(() => {
      fallbackCopy(text);
    });
  } else {
    fallbackCopy(text);
  }
}

function fallbackCopy(text) {
  const textarea = document.createElement('textarea');
  textarea.value = text;
  textarea.style.position = 'fixed';
  textarea.style.opacity = '0';
  document.body.appendChild(textarea);
  textarea.select();
  document.execCommand('copy');
  document.body.removeChild(textarea);
  showCopyFeedback();
}

function showCopyFeedback() {
  // Find the clicked button and briefly change its text
  const btns = document.querySelectorAll('.btn-secondary');
  btns.forEach(btn => {
    if (btn.textContent.includes('Copy')) {
      const original = btn.textContent;
      btn.textContent = '✅ Copied!';
      btn.style.background = '#dcfce7';
      btn.style.color = '#15803d';
      btn.style.borderColor = '#86efac';
      setTimeout(() => {
        btn.textContent = original;
        btn.style.background = '';
        btn.style.color = '';
        btn.style.borderColor = '';
      }, 2000);
    }
  });
}
