var version = "versie 0.03 by www.berggeit.net";
var mtb_data;

// ----------------------------------------------------------------------------
//zeroPad
//
// ----------------------------------------------------------------------------
function zeroPad(num, places)
{
  // zeroPad(5, 2);    // "05"
  // zeroPad(5, 4);    // "0005"
  // zeroPad(5, 6);    // "000005"
  // zeroPad(1234, 2); // "1234" :)
  if (typeof num == "undefined")
	  return num;
  var zero = places - num.toString().length + 1;
  return Array(+(zero > 0 && zero)).join("0") + num;
}

// For todays date;
Date.prototype.today = function () { 
    return ((this.getDate() < 10)?"0":"") + this.getDate() +"/"+(((this.getMonth()+1) < 10)?"0":"") + (this.getMonth()+1) +"/"+ this.getFullYear();
}

// For the time now
Date.prototype.timeNow = function () {
     return ((this.getHours() < 10)?"0":"") + this.getHours() +":"+ ((this.getMinutes() < 10)?"0":"") + this.getMinutes() +":"+ ((this.getSeconds() < 10)?"0":"") + this.getSeconds();
}

String.prototype.toDate = function(format, delimiter) {
    var date = this;
    var formatedDate = null;
    var formatLowerCase = format.toLowerCase();
    var formatItems = formatLowerCase.split(delimiter);
    var dateItems = date.split(delimiter);
    var monthIndex = formatItems.indexOf("mm");
    var monthNameIndex = formatItems.indexOf("mmm");
    var dayIndex = formatItems.indexOf("dd");
    var yearIndex = formatItems.indexOf("yyyy");
    var d = dateItems[dayIndex];
    if (d < 10) {
    	d = "0"+ d;
    }
    if (monthIndex > -1) {
        var month = parseInt(dateItems[monthIndex]);
        month -= 1;
        if (month < 10) {
            month = "0" + month;
        }
        formatedDate = new Date(dateItems[yearIndex], month, d);
    } else if (monthNameIndex > -1) {
        var monthName = dateItems[monthNameIndex];
        month = getMonthIndex(monthName);
        if (month < 10) {
            month = "0" + month;
        }
        formatedDate = new Date(dateItems[yearIndex], month, d);
    }
    return formatedDate;
};

function openInNewTab(url)
{
   console.log("var i = " + url);
   window.open(url, "_blank");
}

// ----------------------------------------------------------------------------
// printOverzicht
//
// ----------------------------------------------------------------------------
function printOverzicht(obj)
{ 
  var temp;
  var year = "2018";
  var month_curr;
  var month_prev = 0;
  var myTable = "<h2>MTB Kalender 2018 - Overzicht van <font color='red'>" + obj.length + " MTB toertochten</font>.</h2>";
  
  myTable += "<table><tr><td>(lijst samengesteld op " + new Date().today() + " " + new Date().timeNow() + " " + version + ")</td></tr></table>";
  
  var weekday = new Array(7);
  weekday[0] = "ZO";
  weekday[1] = "MA";
  weekday[2] = "DI";
  weekday[3] = "WO";
  weekday[4] = "DO";
  weekday[5] = "VR";
  weekday[6] = "ZA";
  
  var prev_getDay = 99;
  
  for (var i = 0; i < obj.length; i++) 
  {
    temp = obj[i].date.split('/');
	month_curr = temp[1];
    if  (month_curr > month_prev)
	{	
      if (month_prev != 0)
        myTable+="</tr></table>";
	  
	  if      (month_curr == "01") month_print = "Januari";
      else if (month_curr == "02") month_print = "Februari";
      else if (month_curr == "03") month_print = "Maart";
      else if (month_curr == "04") month_print = "April";
      else if (month_curr == "05") month_print = "Mei";
      else if (month_curr == "06") month_print = "Juni";
      else if (month_curr == "07") month_print = "Juli";
      else if (month_curr == "08") month_print = "Augustus";
      else if (month_curr == "09") month_print = "September";
      else if (month_curr == "10") month_print = "Oktober";
      else if (month_curr == "11") month_print = "November";
      else if (month_curr == "12") month_print = "December";
	
  	  myTable +="<h2>"+ month_print + " " + year + "</h2>";
	  month_prev = month_curr;
	  
	  myTable += "<table class='overzichttable'>";
      myTable += "<tr><th>Date</th><th>Type</th><th>Event</th><th>Prov</th><th>Locatie</th><th>Afstand</th><th></th><th></th><th></th><th></th></tr>";
	}
	
	var date_temp =	obj[i].date.toDate("dd/MM/yyyy", "/")
    var dag_print = weekday[date_temp.getDay()];
	
	// Print extra blank line BEFORE the start of a new week
	if (date_temp.getDay() > 0 && prev_getDay == 0)
		myTable += "</tr><tr><td>TEST</td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>";
    prev_getDay = date_temp.getDay();
	
    myTable+="<tr>";
	myTable+="<td>" + dag_print + " " + obj[i].date + "</td>";
    myTable+="<td>" + obj[i].type + "</td>";	
	myTable+='<td><button class="button" onclick="openInNewTab(\'' + obj[i].website + '\')">' + obj[i].event + '</button></td>';
	myTable+="<td>" + obj[i].adres.province + "</td>";
    myTable+="<td>" + obj[i].adres.location + "</td>";

	myTable+="<td>" + obj[i].distance + "</td>";
	
	if (obj[i].facebook != "" && typeof obj[i].facebook != "undefined")
	{
	  myTable+="<td><a target='_blank' href='"+ obj[i].facebook  + "'><img src='http://www.berggeit.net/facebook_ss.png'> </a></td>";
	  console.log("FOUND FACEBOOK!!!" + obj[i].facebook);
    }
	else
	{
		console.log("EMPTY FACEBOOK!!!" + obj[i].facebook);
		myTable+="<td></td>";
	}
	
	if (obj[i].instagram != "" && typeof obj[i].instagram != "undefined")
	   myTable+="<td><a target='_blank' href='"+ obj[i].instagram + "'><img src='http://www.berggeit.net/instagram_ss.jpg'></a></td>";
    else
		myTable+="<td></td>";

	if (obj[i].youtube != "" && typeof obj[i].youtube != "undefined")	
	    myTable+="<td><a target='_blank' href='"+ obj[i].youtube   + "'><img src='http://www.berggeit.net/youtube_ss.png'>  </a></td>";
	else
		myTable+="<td></td>";
	
	if (obj[i].twitter != "" && typeof obj[i].twitter != "undefined")	
	    myTable+="<td><a target='_blank' href='"+ obj[i].twitter   + "'><img src='http://www.berggeit.net/larrybird.jpg'>  </a></td>";
	else
		myTable+="<td></td>";

    myTable+="</tr>";
  }  
  myTable+="</table>";
  
  myTable+="<textarea id='JASON' style='display:none'>" + JSON.stringify(obj) + "</textarea>";
  myTable+="<p><a href='javascript:window.print()'>Print dit overzicht</a></td>";
  document.write( myTable);
} 

mtb_data = JSON.parse(data);
printOverzicht(mtb_data);
  


