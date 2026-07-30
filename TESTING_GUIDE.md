# V-Billings Testing Guide

## Quick Start Testing

### Test Account Setup

For testing purposes, use these sample credentials:

```
Email: test@example.com
Full Name: Test User
Business Name: Test Business
Password: Test123
```

## Step-by-Step Testing Guide

### 1. Home Page Test

✅ **Test:** Application loads with login/register options

- [ ] Home page displays with glowing blue theme
- [ ] "Login" and "Register" buttons visible
- [ ] Title "V-Billings" is centered and styled in blue
- [ ] Dark theme background is visible

### 2. Registration Flow Test

✅ **Test:** User can register with valid credentials

1. Click "Register" option
2. Fill in test credentials:
   - [ ] Email: test@example.com
   - [ ] Full Name: Test User
   - [ ] Business Name: Test Business
   - [ ] Password: Test123
   - [ ] Confirm Password: Test123
3. Click "Register" button
4. Expected: Success message, balloons animation, can login

❌ **Negative Tests:**

- [ ] Missing field shows error
- [ ] Invalid email format shows error
- [ ] Password < 6 characters shows error
- [ ] Passwords don't match shows error
- [ ] Duplicate email registration shows error

### 3. Login Flow Test

✅ **Test:** User can login with correct credentials

1. Click "Login" option
2. Enter credentials:
   - [ ] Email: test@example.com
   - [ ] Password: Test123
3. Click "Login" button
4. Expected: Redirected to dashboard, user info displayed in sidebar

❌ **Negative Tests:**

- [ ] Wrong password shows error
- [ ] Non-existent email shows error
- [ ] Empty fields show error
- [ ] Invalid email format shows error

### 4. Dashboard Overview Test

✅ **Test:** Dashboard displays correctly after login

- [ ] User name, email, and business name visible in sidebar
- [ ] Logout button visible and clickable
- [ ] Four tabs visible: Dashboard, Create Bill, Review Bills, Download Bill
- [ ] Dashboard shows metrics: Total Bills, Total Amount, Active Bills
- [ ] Recent bills section visible (empty initially)

### 5. Create Bill Test

✅ **Test:** User can create a bill

1. Go to "Create Bill" tab
2. Fill in bill details:
   - [ ] Bill Number: INV-001
   - [ ] Client Name: John Smith
   - [ ] Client Email: john@example.com
   - [ ] Total Amount: 1000.00
   - [ ] Due Date: Select future date
   - [ ] Description: Test billing
   - [ ] Number of Items: 2

3. Add items:
   - [ ] Item 1: Description: "Consulting Service", Qty: 5, Rate: 100
     - Expected Amount: 500
   - [ ] Item 2: Description: "Development Work", Qty: 10, Rate: 50
     - Expected Amount: 500

4. Click "Create Bill" button
5. Expected: Success message, balloons, bill stored in Google Sheets

❌ **Negative Tests:**

- [ ] Missing required field shows error
- [ ] Zero amount shows error
- [ ] No items shows error

### 6. Review Bills Test

✅ **Test:** User can view and filter bills

1. Go to "Review Bills" tab
2. Expected: Bill created above is listed
3. Test filters:
   - [ ] Filter by Status dropdown works
   - [ ] Search by Bill Number works (INV-001)
   - [ ] Search by Client Name works (John Smith)
4. Click on bill to expand
   - [ ] Bill details display correctly
   - [ ] Items table shows correctly
   - [ ] All amounts displayed accurately

### 7. Download Bill Test

✅ **Test:** User can download bill as PDF

1. Go to "Download Bill" tab
2. Select bill from dropdown
3. Expected: Bill preview shown
   - [ ] Bill number, client, and dates visible
   - [ ] Items table displayed
   - [ ] Total amount shown correctly
4. Click "Download as PDF" button
5. Expected: PDF file downloaded with name "INV-001.pdf"
6. Open PDF and verify:
   - [ ] Business name, email at top
   - [ ] Bill number and date
   - [ ] Client information
   - [ ] Line items with quantities, rates, amounts
   - [ ] Total amount correctly calculated
   - [ ] Professional formatting with blue theme colors

### 8. Logout Test

✅ **Test:** User logout works correctly

1. Find "Logout" button in sidebar
2. Click "Logout"
3. Expected: Redirected to home page, login/register options visible

### 9. UI Theme Test

✅ **Test:** Dark theme with glowing blue applied

- [ ] All input fields have blue borders
- [ ] Buttons have gradient blue background
- [ ] Headings are glowing blue
- [ ] Background is dark (near black)
- [ ] Text is light colored for contrast
- [ ] Hover effects on buttons work (glow brightens)
- [ ] Cards have subtle blue glow effect
- [ ] Tables have proper styling with blue headers

### 10. Multi-Bill Test

✅ **Test:** System handles multiple bills correctly

1. Create 3-4 different bills with different clients
2. Dashboard should show:
   - [ ] Total Bills count increases
   - [ ] Total Amount sums correctly
   - [ ] Active Bills count correct
   - [ ] Recent bills list shows all bills
3. Review Bills tab:
   - [ ] All bills listed
   - [ ] Filter and search work across multiple bills
4. Download Bill tab:
   - [ ] All bills available in dropdown
   - [ ] Can download each bill as PDF

## Google Sheets Verification

After each test, verify data in Google Sheets:

1. Open "V-Billings-DB" Google Sheet
2. Check "Users" worksheet:
   - [ ] Test user email, name, business name present
   - [ ] Password hash stored (not plain text)
   - [ ] Created date recorded
3. Check "Bills" worksheet:
   - [ ] All created bills present
   - [ ] Bill details match what was entered
   - [ ] Items JSON stored correctly
   - [ ] Status shows "Active"

## Performance Test

- [ ] App loads within 3 seconds
- [ ] Form submission processed within 2 seconds
- [ ] Searching/filtering bills is instant
- [ ] PDF generation takes less than 5 seconds
- [ ] No lag in UI responsiveness

## Browser Compatibility Test

Test on multiple browsers:

- [ ] Chrome/Edge
- [ ] Firefox
- [ ] Safari (if on Mac)

## Mobile Test

- [ ] App displays on mobile screen
- [ ] All buttons are clickable on mobile
- [ ] Forms are readable on mobile
- [ ] PDF download works on mobile

## Error Handling Test

- [ ] Network error shows appropriate message
- [ ] Database error shows user-friendly message
- [ ] Invalid data shows specific error
- [ ] Missing file (credentials.json) shows helpful error

## Security Test

- [ ] Password not displayed in plain text
- [ ] Password field is masked
- [ ] Session state properly managed on logout
- [ ] Refreshing page after logout shows login page
- [ ] No sensitive data in browser console

## Test Report Template

```
Test Date: ________________
Tester: ___________________
Environment: Streamlit v1.28.1

PASSED: ___ / 50 tests
FAILED: ___ / 50 tests

Critical Issues: ___________
Minor Issues: _______________

Comments: __________________
```

## Automated Testing (Optional)

To create automated tests, you can use pytest:

```bash
pip install pytest playwright
```

Then create tests using Playwright for Streamlit interaction testing.

---

**Testing Checklist Complete!** ✅
