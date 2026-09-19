// ====================================================================
// GOOGLE APPS SCRIPT FOR V-BILLINGS (Bills & Users Tab Database)
// Paste this code into Extensions > Apps Script in your Google Sheet
// and Deploy as Web App (Execute as: Me, Access: Anyone)
// ====================================================================

function doPost(e) {
  try {
    var data = JSON.parse(e.postData.contents);
    var action = data.action;
    var ss = SpreadsheetApp.getActiveSpreadsheet();

    // 1. REGISTER USER ACTION (Stores user profile in "Users" tab)
    if (action === "register_user") {
      var userSheet = ss.getSheetByName("Users");
      if (!userSheet) {
        userSheet = ss.insertSheet("Users");
        userSheet.appendRow([
          "Email", "Password", "Business Name", "Subtitle", 
          "Tagline", "Mantra", "Owner", "Number", "Address", 
          "Logo Path", "Created Date"
        ]);
        userSheet.getRange("1:1").setFontWeight("bold").setBackground("#D9EAD3");
      }

      var email = (data.email || "").trim().toLowerCase();
      var password = data.password || "";

      // Check if user already exists
      var values = userSheet.getDataRange().getValues();
      for (var i = 1; i < values.length; i++) {
        if (String(values[i][0]).trim().toLowerCase() === email) {
          return ContentService.createTextOutput(JSON.stringify({
            status: "error",
            message: "User email already exists in sheet database."
          })).setMimeType(ContentService.MimeType.JSON);
        }
      }

      // Append new user row
      userSheet.appendRow([
        email,
        password,
        data.business_name || "",
        data.subtitle || "",
        data.tagline || "",
        data.mantra || "",
        data.owner || "",
        data.number || "",
        data.address || "",
        data.logo_path || "",
        new Date().toISOString()
      ]);

      return ContentService.createTextOutput(JSON.stringify({
        status: "success",
        message: "User registered successfully in Users tab"
      })).setMimeType(ContentService.MimeType.JSON);
    }

    // 2. LOGIN USER ACTION (Verifies credentials against "Users" tab)
    if (action === "login_user") {
      var userSheet = ss.getSheetByName("Users");
      if (!userSheet) {
        return ContentService.createTextOutput(JSON.stringify({
          status: "error",
          message: "No registered users found."
        })).setMimeType(ContentService.MimeType.JSON);
      }

      var email = (data.email || "").trim().toLowerCase();
      var password = data.password || "";

      var values = userSheet.getDataRange().getValues();
      for (var i = 1; i < values.length; i++) {
        var sheetEmail = String(values[i][0]).trim().toLowerCase();
        var sheetPwd = String(values[i][1]).trim();

        if (sheetEmail === email && sheetPwd === password) {
          var userObj = {
            email: values[i][0],
            password: values[i][1],
            business_name: values[i][2],
            subtitle: values[i][3],
            tagline: values[i][4],
            mantra: values[i][5],
            owner: values[i][6],
            number: values[i][7],
            address: values[i][8],
            logo_path: values[i][9]
          };
          return ContentService.createTextOutput(JSON.stringify({
            status: "success",
            user: userObj
          })).setMimeType(ContentService.MimeType.JSON);
        }
      }

      return ContentService.createTextOutput(JSON.stringify({
        status: "error",
        message: "Invalid email or password."
      })).setMimeType(ContentService.MimeType.JSON);
    }

    // 3. FETCH ALL USERS ACTION
    if (action === "fetch_users") {
      var userSheet = ss.getSheetByName("Users");
      if (!userSheet) {
        return ContentService.createTextOutput(JSON.stringify({
          status: "success",
          users: []
        })).setMimeType(ContentService.MimeType.JSON);
      }
      var values = userSheet.getDataRange().getValues();
      var userList = [];
      for (var i = 1; i < values.length; i++) {
        userList.push({
          email: values[i][0],
          password: values[i][1],
          business_name: values[i][2],
          subtitle: values[i][3],
          tagline: values[i][4],
          mantra: values[i][5],
          owner: values[i][6],
          number: values[i][7],
          address: values[i][8],
          logo_path: values[i][9]
        });
      }
      return ContentService.createTextOutput(JSON.stringify({
        status: "success",
        users: userList
      })).setMimeType(ContentService.MimeType.JSON);
    }

    // 4. BILLS TAB ACTIONS (push, fetch, delete)
    var billSheet = ss.getSheetByName("Bills");
    if (!billSheet) {
      billSheet = ss.insertSheet("Bills");
      billSheet.appendRow([
        "Bill ID", "User Email", "Business Name", "Bill Number", 
        "Client Name", "Client Email", "Amount", "Description", 
        "Created Date", "Items JSON", "Subtractive Label", "Subtractive Amount", "Subtractive Rows JSON"
      ]);
      billSheet.getRange("1:1").setFontWeight("bold").setBackground("#CFE2F3");
    } else if (billSheet.getLastColumn() < 13) {
      billSheet.getRange(1, 13).setValue("Subtractive Rows JSON").setFontWeight("bold").setBackground("#CFE2F3");
    }

    if (action === "push") {
      var targetId = String(data.bill_id || data.b_num).trim();
      var values = billSheet.getDataRange().getValues();
      var foundRow = -1;
      for (var i = 1; i < values.length; i++) {
        if (String(values[i][0]).trim() === targetId || String(values[i][3]).trim() === targetId) {
          foundRow = i + 1;
          break;
        }
      }

      var subRows = data.subtractive_rows || [];
      var subAmt = Number(data.subtractive_amount) || 0;
      var subLbl = data.subtractive_label || "";
      if (subRows.length > 0 && !subAmt) {
        for (var s = 0; s < subRows.length; s++) {
          subAmt += Number(subRows[s].amount) || 0;
        }
      }
      if (subRows.length > 0 && !subLbl) {
        var lbls = [];
        for (var s = 0; s < subRows.length; s++) {
          if (subRows[s].label) lbls.push(subRows[s].label);
        }
        subLbl = lbls.join(", ");
      }

      var rowData = [
        data.bill_id || data.b_num,
        data.user_email || "",
        data.business_name || "",
        data.b_num || "",
        data.c_name || "",
        data.c_phone || "",
        data.amount || 0,
        data.notes || "",
        data.date || new Date().toISOString().substring(0,10),
        JSON.stringify(data.items || []),
        subLbl,
        subAmt,
        JSON.stringify(subRows)
      ];

      if (foundRow > 0) {
        billSheet.getRange(foundRow, 1, 1, rowData.length).setValues([rowData]);
      } else {
        billSheet.appendRow(rowData);
      }

      return ContentService.createTextOutput(JSON.stringify({
        status: "success",
        message: foundRow > 0 ? "Invoice updated in Bills tab" : "Invoice pushed to Bills tab"
      })).setMimeType(ContentService.MimeType.JSON);
    }

    if (action === "fetch") {
      var values = billSheet.getDataRange().getValues();
      var userEmailFilter = (data.user_email || "").trim().toLowerCase();
      var billsList = [];

      for (var i = 1; i < values.length; i++) {
        var rowEmail = String(values[i][1]).trim().toLowerCase();
        if (!userEmailFilter || rowEmail === userEmailFilter) {
          billsList.push({
            "Bill ID": values[i][0],
            "User Email": values[i][1],
            "Business Name": values[i][2],
            "Bill Number": values[i][3],
            "Client Name": values[i][4],
            "Client Email": values[i][5],
            "Amount": values[i][6],
            "Description": values[i][7],
            "Created Date": values[i][8],
            "Items JSON": values[i][9],
            "subtractive_label": values[i][10] || "",
            "subtractive_amount": values[i][11] || 0,
            "Subtractive Rows JSON": values[i][12] || ""
          });
        }
      }
      return ContentService.createTextOutput(JSON.stringify({
        status: "success",
        bills: billsList
      })).setMimeType(ContentService.MimeType.JSON);
    }

    if (action === "delete") {
      var targetId = String(data.bill_id || data.b_num).trim();
      var values = billSheet.getDataRange().getValues();
      for (var i = values.length - 1; i >= 1; i--) {
        if (String(values[i][0]).trim() === targetId || String(values[i][3]).trim() === targetId) {
          billSheet.deleteRow(i + 1);
        }
      }
      return ContentService.createTextOutput(JSON.stringify({
        status: "success",
        message: "Invoice deleted from Bills tab"
      })).setMimeType(ContentService.MimeType.JSON);
    }

    return ContentService.createTextOutput(JSON.stringify({
      status: "error",
      message: "Unknown action"
    })).setMimeType(ContentService.MimeType.JSON);

  } catch(err) {
    return ContentService.createTextOutput(JSON.stringify({
      status: "error",
      message: err.toString()
    })).setMimeType(ContentService.MimeType.JSON);
  }
}
