// Question Validation Script for obgyn.questions collection
// Run with: mongosh --quiet -f validate_questions.js

db = db.getSiblingDB('obgyn');

const MIN_QUESTION_LENGTH = 20;
const MIN_EXPLANATION_LENGTH = 500; // Explanations should be thorough (500+ chars)
const MIN_EXPLANATION_WORDS = 100; // Explanations should have at least 100 words

let issues = [];

print('Starting validation of ' + db.questions.countDocuments() + ' questions...\n');

// Initialize counters
let stats = {
  total: 0,
  withIssues: 0,
  missingQuestionText: 0,
  emptyQuestionText: 0,
  shortQuestionText: 0,
  missingOptions: 0,
  wrongOptionCount: 0,
  missingOptionContent: 0,
  emptyOptionContent: 0,
  noCorrectAnswer: 0,
  missingExplanation: 0,
  emptyExplanation: 0,
  shortExplanation: 0,
  inadequateExplanationWords: 0
};

// Helper function to check explanation quality
function checkExplanationQuality(explanation) {
  let qualityIssues = [];
  
  if (explanation === null || explanation === undefined) {
    return ['MISSING explanation field'];
  }
  
  if (typeof explanation !== 'string') {
    return ['EXPLANATION is not a string'];
  }
  
  if (explanation.trim() === '') {
    return ['EMPTY explanation'];
  }
  
  // Check minimum length for thoroughness
  if (explanation.length < MIN_EXPLANATION_LENGTH) {
    qualityIssues.push('SHORT explanation (' + explanation.length + ' chars, minimum: ' + MIN_EXPLANATION_LENGTH + ')');
  }
  
  // Check word count
  let wordCount = explanation.split(/\s+/).filter(w => w.length > 0).length;
  if (wordCount < MIN_EXPLANATION_WORDS) {
    qualityIssues.push('INADEQUATE explanation word count (' + wordCount + ' words, minimum: ' + MIN_EXPLANATION_WORDS + ')');
  }
  
  return qualityIssues;
}

// Process all questions
db.questions.find().sort({test_name: 1, question_number: 1}).forEach(doc => {
  stats.total++;
  let docIssues = [];
  
  // Check question_text
  if (!doc.question_text && doc.question_text !== '') {
    stats.missingQuestionText++;
    docIssues.push('MISSING question_text field');
  } else if (doc.question_text.trim() === '') {
    stats.emptyQuestionText++;
    docIssues.push('EMPTY question_text');
  } else if (doc.question_text.length < MIN_QUESTION_LENGTH) {
    stats.shortQuestionText++;
    docIssues.push('SHORT question_text (' + doc.question_text.length + ' chars)');
  }
  
  // Check options array
  if (!doc.options) {
    stats.missingOptions++;
    docIssues.push('MISSING options field');
  } else {
    // Check option count (should have at least 2 options)
    if (doc.options.length < 2) {
      stats.wrongOptionCount++;
      docIssues.push('WRONG option count: ' + doc.options.length + ' options');
    }
    
    // Check each option
    let correctCount = 0;
    doc.options.forEach((opt, idx) => {
      if (opt.content === null || opt.content === undefined) {
        stats.missingOptionContent++;
        docIssues.push('MISSING content in option ' + (idx + 1));
      } else if (typeof opt.content === 'string' && opt.content.trim() === '') {
        stats.emptyOptionContent++;
        docIssues.push('EMPTY content in option ' + (idx + 1));
      }
      
      if (opt.isCorrect === true) {
        correctCount++;
      }
    });
    
    // Check for at least one correct answer
    if (correctCount === 0) {
      stats.noCorrectAnswer++;
      docIssues.push('NO correct answer marked');
    }
  }
  
  // Check explanation
  let explanationIssues = checkExplanationQuality(doc.explanation);
  if (explanationIssues.length > 0) {
    explanationIssues.forEach(issue => {
      docIssues.push(issue);
      if (issue.includes('MISSING')) stats.missingExplanation++;
      else if (issue.includes('EMPTY')) stats.emptyExplanation++;
      else if (issue.includes('SHORT')) stats.shortExplanation++;
      else if (issue.includes('INADEQUATE')) stats.inadequateExplanationWords++;
    });
  }
  
  // Record issues
  if (docIssues.length > 0) {
    stats.withIssues++;
    issues.push({
      _id: doc._id,
      test_name: doc.test_name,
      question_number: doc.question_number,
      question_preview: doc.question_text ? doc.question_text.substring(0, 100) + '...' : '(no text)',
      issues: docIssues
    });
  }
});

// Generate markdown report
let report = `# Question Validation Report

**Generated:** ${new Date().toISOString()}
**Database:** obgyn
**Collection:** questions

## Summary Statistics

| Metric | Count |
|--------|-------|
| Total Questions | ${stats.total} |
| Questions with Issues | ${stats.withIssues} |
| Questions OK | ${stats.total - stats.withIssues} |

## Issue Breakdown

| Issue Type | Count |
|------------|-------|
| Missing question_text field | ${stats.missingQuestionText} |
| Empty question_text | ${stats.emptyQuestionText} |
| Short question_text (<${MIN_QUESTION_LENGTH} chars) | ${stats.shortQuestionText} |
| Missing options field | ${stats.missingOptions} |
| Wrong option count (<2 options) | ${stats.wrongOptionCount} |
| Missing option content | ${stats.missingOptionContent} |
| Empty option content | ${stats.emptyOptionContent} |
| No correct answer marked | ${stats.noCorrectAnswer} |
| **Missing explanation field** | ${stats.missingExplanation} |
| Empty explanation | ${stats.emptyExplanation} |
| Short explanation (<${MIN_EXPLANATION_LENGTH} chars) | ${stats.shortExplanation} |
| Inadequate explanation word count (<${MIN_EXPLANATION_WORDS} words) | ${stats.inadequateExplanationWords} |

---

## Detailed Issues List

`;

if (issues.length === 0) {
  report += '\n*No issues found! All questions passed validation.*\n';
} else {
  issues.forEach((item, idx) => {
    report += `### ${idx + 1}. Test: ${item.test_name}, Question #${item.question_number}

**Document ID:** \`${item._id}\`

**Question Preview:** ${item.question_preview}

**Issues:**
`;
    item.issues.forEach(issue => {
      report += `- ${issue}\n`;
    });
    report += '\n---\n\n';
  });
}

// Output to console
print('=== VALIDATION COMPLETE ===');
print('Total questions: ' + stats.total);
print('Questions with issues: ' + stats.withIssues);
print('');
print('Issue breakdown:');
print('  Missing question_text: ' + stats.missingQuestionText);
print('  Empty question_text: ' + stats.emptyQuestionText);
print('  Short question_text: ' + stats.shortQuestionText);
print('  Missing options: ' + stats.missingOptions);
print('  Wrong option count: ' + stats.wrongOptionCount);
print('  Missing option content: ' + stats.missingOptionContent);
print('  Empty option content: ' + stats.emptyOptionContent);
print('  No correct answer: ' + stats.noCorrectAnswer);
print('  Missing explanation: ' + stats.missingExplanation);
print('  Empty explanation: ' + stats.emptyExplanation);
print('  Short explanation: ' + stats.shortExplanation);
print('  Inadequate explanation words: ' + stats.inadequateExplanationWords);
print('');
print('=== MARKDOWN REPORT ===');
print(report);
