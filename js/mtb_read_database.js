var version = "versie 0.04 by www.berggeit.net";
var mtb_data;

var mtb_videos = [
  "qYEUYjamWUI", // Ardennes Trophy 2019
  "DSZyPwFL_9k", // Transvulcania 2019
  "BVSyHLvI26Q", // Vossem 2018
  "_d6eIdsTZus", // La Grande Leezienne 2017
  "qWF8auzD73o", // Houffalize 2017
  "i8fw-fSXO7Q", // Annapurna 2016
  "Gvj-QPsbY1M", // Bertem 2017
  "n73vaeOL4j8", // Vress-sur-Semois 2017
  "zTCkdBZE8FI", // Canterbury 2017
  "6t4SvHE3l4g", // Vosges 2017
  "MK9H06CRYeY", // Aubin 2017
  "g_GocJuNTv4"  // Kampenhout 2014
]; 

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

function getWeek(date) {
  if (!(date instanceof Date)) date = new Date();

  // ISO week date weeks start on Monday, so correct the day number
  var nDay = (date.getDay() + 6) % 7;

  // ISO 8601 states that week 1 is the week with the first Thursday of that year
  // Set the target date to the Thursday in the target week
  date.setDate(date.getDate() - nDay + 3);

  // Store the millisecond value of the target date
  var n1stThursday = date.valueOf();

  // Set the target to the first Thursday of the year
  // First, set the target to January 1st
  date.setMonth(0, 1);

  // Not a Thursday? Correct the date to the next Thursday
  if (date.getDay() !== 4) {
    date.setMonth(0, 1 + ((4 - date.getDay()) + 7) % 7);
  }

  // The week number is the number of weeks between the first Thursday of the year
  // and the Thursday in the target week (604800000 = 7 * 24 * 3600 * 1000)
  return 1 + Math.ceil((n1stThursday - date) / 604800000);
}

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
  var year;
  var year_prev = 0;
  var month_curr;
  var month_prev = 0;
  var myTable = "<h2>BAMS MTB Kalender 2020/2021</h2>";
  var today = new Date().today();
  
  myTable += "<table id='2018_MTBLIST'><tr><td>(lijst samengesteld op " + today + " " + new Date().timeNow() + " " + version + ")</td></tr></table>";
  
  myTable += "<div class='fb-like' data-href='http://www.berggeit.net/index.html#2018_MTBLIST' data-layout='button_count' data-action='like' data-size='small' data-show-faces='true' data-share='false'></div>";
  myTable += '<a href="https://twitter.com/share" class="twitter-share-button" data-url="http://www.berggeit.net/index.html#2018_MTBLIST" data-text="MTB Kalender 2020" data-via="" data-hashtags="">Tweet</a><script>!function(d,s,id){var js,fjs=d.getElementsByTagName(s)[0];if(!d.getElementById(id)){js=d.createElement(s);js.id=id;js.src="//platform.twitter.com/widgets.js";fjs.parentNode.insertBefore(js,fjs);}}(document,"script","twitter-wjs");</script>';

  var weekday = new Array(7);
  weekday[0] = "ZO";
  weekday[1] = "MA";
  weekday[2] = "DI";
  weekday[3] = "WO";
  weekday[4] = "DO";
  weekday[5] = "VR";
  weekday[6] = "ZA";
  
  var prev_dag_print = "  ";
  
  var week_number = 0;
  var week_number_prev = 0;
  var banner = false;
  
  var bams_count = 0; 
  var bams_count_total = 0;
  var bams_count_str = '';
  
  for (var i = 0; i < obj.length; i++) 
  {
    if (obj[i].bams == "yes")
      bams_count_total = bams_count_total + 1;
  }

  for (var i = 0; i < obj.length; i++) 
  {
	// toon geen eventen in het verleden
	//if (obj[i].date < today)
	//	continue;
	
	temp = obj[i].date.split('/');
	month_curr = temp[1];
	year = temp[2]
	
    if  (month_curr > month_prev || year != year_prev)
	{	  
      if (month_prev != 0)
      {
    	myTable+="</tr></table>";
		prev_dag_print = "  ";
	  }
	  	  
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

      myTable += '<p align="center"><iframe width="740"src="https://www.youtube.com/embed/' + mtb_videos[month_curr - 1] +'?rel=0&amp;controls=0&amp;showinfo=0" frameborder="0" allow="autoplay; encrypted-media" allowfullscreen></iframe>';
	  
  	  myTable +="<h2>"+ month_print + " " + year + "</h2>";
	  banner = true;
	  month_prev = month_curr;
	  year_prev = year;
	  
	  myTable += "<table class='overzichttable'>";
      myTable += "<tr><th></th><th>Date</th><th>Event</th><th>Locatie</th><th>Afstanden[km]</th><th></th><th></th><th></th><th></th></tr>";
	}
	
	// dag van de week
	var date = obj[i].date.toDate("dd/MM/yyyy", "/");
    var dag_print = weekday[date.getDay()];
	
    // weeknummer
    week_number = getWeek(date);
	
	// Print extra header for start of a new week
	if (week_number != week_number_prev && !banner)
	{
		myTable+="</table><table class='overzichttable'>";
        //myTable += "<tr height = 5px><th></th><th></th><th></th><th></th><th></th><th></th><th></th><th></th><th></th><th></th><th></th></tr>";
		myTable += "<tr><th></th><th>Date</th><th>Event</th><th>Locatie</th><th>Afstanden[km]</th><th></th><th></th><th></th><th></th></tr>";
		prev_dag_print = "  ";
	}
	banner = false;
	week_number_prev = week_number;
	
	if (dag_print == prev_dag_print)
	{
		dag_print = "  ";
	}
	date = obj[i].date.toDate("dd/MM/yyyy", "/")
	prev_dag_print = weekday[date.getDay()];
	
	if (obj[i].bams == "yes")
	{
		font = '<bold><font color="red">';
		image = '<img src="o2mc_s.png"> ';
		bams_count++;
		bams_count_str = ' (' + bams_count + '/' + bams_count_total + ')';
	}
	else
	{
		font = '<font color="black">';
		image = '';
		bams_count_str = '';
	}
    myTable+="<tr>";
	myTable+="<td>" + font + dag_print   + "</font>" + "</td>";
	myTable+="<td>" + font + obj[i].date + "</font>" + "</td>";
    //myTable+="<td>" + font + obj[i].type + "</font>" + "</td>";	
	
	myTable+='<td><button class="button" onclick="openInNewTab(\'' + obj[i].website + '\')">' + image + font + obj[i].event + '</font></bold>' + '</button></td>';
	//myTable+="<td>" + font + obj[i].adres.province + "</font>" + "</td>";
    myTable+="<td>" + font + obj[i].adres.location + "</font>" + "</td>";

	myTable+="<td>" + font + obj[i].distance + "</font>" + "</td>";
	
	if (obj[i].facebook != "" && typeof obj[i].facebook != "undefined")
	  myTable+="<td><a target='_blank' href='"+ obj[i].facebook  + "'><img src='http://www.berggeit.net/facebook_ss.png'> </a></td>";
	else
		myTable+="<td></td>";
	
	if (obj[i].instagram != "" && typeof obj[i].instagram != "undefined")
	   myTable+="<td><a target='_blank' href='"+ obj[i].instagram + "'><img src='http://www.berggeit.net/instagram_s.jpg'></a></td>";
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
  


